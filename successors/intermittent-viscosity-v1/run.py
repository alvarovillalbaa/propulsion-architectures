"""Capture and independently audit the complete switched-viscosity envelope."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

import audit
import kernel

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = 'successors/variable-damping-v1/results/study.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def inputs(pin):
    path = HERE/'freeze.json'
    if digest(path) != pin:
        raise ValueError('frozen protocol digest mismatch')
    freeze = load(path)
    for base, files in ((HERE,freeze['files_sha256']), (OWNER,freeze['source_files_sha256'])):
        for name, expected in files.items():
            if digest(base/name) != expected:
                raise ValueError(f'changed frozen input: {name}')
    protocol = load(HERE/'protocol.json')
    if (protocol['source_files_sha256'] != freeze['source_files_sha256'] or
            protocol['version'] != freeze['version']):
        raise ValueError('protocol or source pin mismatch')
    return protocol,load(OWNER/SOURCE)


def study(protocol, parent, freeze):
    families = []
    for family in parent['families']:
        operator = parent['operators'][family['operator_id']]
        amin,amax = map(Q,family['alpha_interval_s_minus1'])
        tmin,tmax = map(Q,family['tau_interval_s'])
        L,L0,eta = (Q(operator[k]) for k in ('L_s_minus2','L0_s_minus2','relative_centrifugal_form_upper'))
        state = 'PURE_VISCOSITY' if tmax>0 and amax==0 else 'MIXED_VISCOSITY' if tmax>0 else (
            'MASS_ONLY_PARENT' if amax>0 else 'ZERO_PEAK_PARENT')
        result = {'family_id':family['family_id'],'status':state,'parent_status':family['status'],
                  'operator_id':family['operator_id'],'scenarios':[]}
        if tmax>0:
            beta = max(L0,(1-eta)*L)
            d,h = amin+tmin*beta,amax/L+tmax
            ell = kernel.spectral_floor(L,protocol['frequency_root_bits'])
            result.update({'beta_s_minus2':beta,'active_floor_s_minus1':d,
                           'form_upper_s':h,'angular_frequency_lower_s_minus1':ell,
                           'scenarios':kernel.scenarios(d,h,ell,protocol)})
        families.append(result)
    roles = []
    duration = Q(protocol['window_s'])
    for old in parent['target_roles']:
        family = families[old['family_id']]
        results = [kernel.select_time(s,old['target_power'],duration) for s in family['scenarios']]
        roles.append({**old,'viscosity_scope':family['status'],'scenarios':results})
    counts = {'families':len(families),'views':len(parent['views']),'targets':len(roles),
              'viscosity_families':sum(bool(f['scenarios']) for f in families),
              'viscosity_targets':sum(bool(r['scenarios']) for r in roles),
              'pure_viscosity_families':sum(f['status']=='PURE_VISCOSITY' for f in families)}
    if counts != protocol['cohort']:
        raise ValueError('registered source cohort mismatch')
    decisions = Counter(s['status'] for role in roles for s in role['scenarios'])
    counts.update({'certified_scenario_targets':decisions['CERTIFIED'],
                   'inconclusive_scenario_targets':decisions['BOUND_INCONCLUSIVE']})
    return {'status':'PASS','version':protocol['version'],'freeze_sha256':freeze,'counts':counts,
            'source_files_sha256':protocol['source_files_sha256'],'window_s':protocol['window_s'],
            'families':families,'views':parent['views'],'target_roles':roles,
            'new_measurements':0,'physical_validation':False,'operating_authority':'none'}


def encoded(data):
    def convert(value):
        if isinstance(value,Q):
            return str(value)
        raise TypeError(f'unsupported output: {type(value)}')

    return (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False,default=convert)+'\n').encode()


def store(path, data, capture):
    contents = encoded(data)
    if capture:
        with path.open('xb') as stream:
            stream.write(contents)
    elif path.read_bytes()!=contents:
        raise ValueError(f'outcome differs: {path.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True)
    args = parser.parse_args()
    protocol,parent = inputs(args.freeze_sha256)
    capture = args.mode=='capture'
    out = HERE/'results'
    if capture:
        out.mkdir()
        store(out/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'preserve_on_failure':True},True)
    model = study(protocol,parent,args.freeze_sha256)
    store(out/'study.json',model,capture)
    check = audit.run(protocol,parent,model)
    store(out/'audit.json',check,capture)
    print(json.dumps({'status':'PASS','counts':model['counts'],'scientific_sha256':
                      {n:digest(out/f'{n}.json') for n in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()
