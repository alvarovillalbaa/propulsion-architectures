"""Frozen resource-limited AE03 matrix and exact-byte offline replay."""

import argparse
import hashlib
import json
from pathlib import Path
import dispatch as model
import checker

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'continuous-buffer-energy-v1.0.1'
VERSION = 'ae03/delivered-coolant/1.0.0'
FILES = ('README.md', 'reference.md', 'protocol.json', 'inputs.json', 'source-contract.json',
         'dispatch.py', 'checker.py', 'study.py', 'development.json', 'tests/README.md', 'tests/unit/test_dispatch.py')
QUANTITIES = model.ENERGIES + model.THERMAL


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def encoded(value): return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
def exclusive(path, value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream: stream.write(encoded(value))
    return sha(path)


def sources():
    contract = load(HERE/'source-contract.json')
    required = {'src/propulsion_architectures/model.py', 'successors/continuous-buffer-energy-v1.0.1/inputs.json',
                'successors/continuous-buffer-energy-v1.0.1/results/study.json', 'successors/continuous-coolant-v1/results/study.json',
                'successors/continuous-coolant-v1/thermal.py', 'successors/continuous-coolant-v1/reference.py'}
    if not required <= set(contract['files']): raise ValueError('mandatory parent absent')
    for name, meta in contract['files'].items():
        path = (OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER): raise ValueError('source escape')
        if sha(path) != meta['sha256'] or path.stat().st_size != meta['bytes']: raise ValueError('source drift:'+name)


def checked(freeze):
    if sha(HERE/'freeze.json') != freeze: raise ValueError('external freeze differs')
    f = load(HERE/'freeze.json')
    if f['version'] != VERSION or set(f['files']) != set(FILES): raise ValueError('freeze closure differs')
    for name, digest in f['files'].items():
        if sha(HERE/name) != digest: raise ValueError('frozen source changed:'+name)
    sources()
    p, data, parent = load(HERE/'protocol.json'), load(HERE/'inputs.json'), load(PARENT/'inputs.json')
    if p['version'] != VERSION or p['refinement_factors'] != [1,4,16,64] or p['expected_conditions'] != 36: raise ValueError('matrix differs')
    if p['fc_fractions'] != [.4,.6,1.] or p['ambient_conditions'] != list(model.CONDITIONS): raise ValueError('condition registration differs')
    if [v['profile_id'] for v in parent['profiles']] != p['profile_ids']: raise ValueError('profile registration differs')
    if len(data['designs']) != 18 or len({(v['profile_id'],v['fc_fraction']) for v in data['designs']}) != 18: raise ValueError('design matrix differs')
    return p, data, parent


def combine(levels):
    result = {k: [str(max(model.D(v['bounds'][k][0]) for v in levels)), str(min(model.D(v['bounds'][k][1]) for v in levels))] for k in QUANTITIES}
    if any(model.D(a)>model.D(z) for a,z in result.values()): raise ValueError('empty refinement intersection')
    return result


def derived(bounds, limit):
    lo, hi = map(model.D, bounds['unmet_shaft_J'])
    service = 'PASS' if hi == 0 else 'FAIL' if lo > 0 else 'INDETERMINATE'
    a, z = map(model.D, bounds['maximum_temperature_K'])
    temperature = 'PASS' if z <= model.D(limit) else 'FAIL' if a > model.D(limit) else 'INDETERMINATE'
    width = model.b.HIGH.subtract(z,a)
    unmet_width = model.b.HIGH.divide(model.b.HIGH.subtract(hi,lo), model.D(bounds['requested_shaft_J'][0]))
    combined = 'FAIL' if 'FAIL' in (service,temperature) else 'PASS' if service == temperature == 'PASS' else 'INDETERMINATE'
    return {'requested_service_screen': service, 'temperature_screen': temperature, 'service_and_temperature_screen': combined,
            'temperature_width_K': str(width), 'temperature_width_diagnostic': 'RESOLVED' if width <= model.D('.05') else 'UNRESOLVED',
            'unmet_relative_width': str(unmet_width), 'unmet_width_diagnostic': 'RESOLVED' if unmet_width <= model.D('.01') else 'UNRESOLVED',
            'global_aircraft_feasibility': 'unknown'}


def header(freeze):
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
            'evidence_class':'synthetic_fixture','new_measurements':0,'new_holdout':False,'physical_validation':False,
            'global_aircraft_feasibility':'unknown','operating_authority':'none'}


def compute(freeze, cross=False):
    p, data, parent = checked(freeze)
    designs = {(v['profile_id'],v['fc_fraction']):v for v in data['designs']}
    rows = []
    for profile in parent['profiles']:
        for fraction in p['fc_fractions']:
            design = designs[(profile['profile_id'],fraction)]
            try:
                levels = [(checker.solve if cross else model.solve)(profile['mission'], parent['card'], design, factor) for factor in p['refinement_factors']]
                for name in model.CONDITIONS:
                    condition_levels = [{'factor':v['factor'],'cells':v['cells'],'regimes':v['regimes'],
                                         'bounds':{**v['bounds'],**v['conditions'][name]['bounds']}} for v in levels]
                    bounds = combine(condition_levels)
                    rows.append({'profile_id':profile['profile_id'],'fc_fraction':fraction,'ambient_condition':name,'status':'PASS',
                                 'levels':condition_levels,'bounds':bounds,**derived(bounds,parent['card']['thermal']['maximum_K'])})
            except Exception as exc:
                for name in model.CONDITIONS:
                    rows.append({'profile_id':profile['profile_id'],'fc_fraction':fraction,'ambient_condition':name,
                                 'status':'FAIL','retained_failure':type(exc).__name__+':'+str(exc)})
        print(json.dumps({'profile_completed':profile['profile_id'],'mode':'crosscheck' if cross else 'primary','rows':len(rows)}),flush=True)
    checked(freeze)
    return {**header(freeze),'status':'PASS' if len(rows)==36 and all(r['status']=='PASS' for r in rows) else 'FAIL',
            'condition_count':len(rows),'rows':rows,'arithmetic':'Decimal80_separate_ops_shared_dispatch' if cross else 'Decimal60_primary'}


def compare(study, other):
    if study['status'] != 'PASS' or other['status'] != 'PASS': raise ValueError('incomplete accepted matrix')
    checks = 0
    for a,z in zip(study['rows'],other['rows']):
        if any(a[k]!=z[k] for k in ('profile_id','fc_fraction','ambient_condition')): raise ValueError('row identity differs')
        for source, reference in [(a,z), *zip(a['levels'],z['levels'])]:
            for key in QUANTITIES:
                lo,hi=map(model.D,source['bounds'][key]); x,y=map(model.D,reference['bounds'][key])
                if not lo<=x<=y<=hi: raise ValueError('arithmetic crosscheck not contained:'+str((a['profile_id'],a['fc_fraction'],a['ambient_condition'],key)))
                checks += 1
    return checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','capture','crosscheck','replay','crosscheck-replay'))
    for name in ('freeze','study','crosscheck'): parser.add_argument('--'+name+'-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists(): raise ValueError('first outcome exists')
        sources(); print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}})); return
    checked(args.freeze_sha256)
    cross=args.action.startswith('crosscheck'); replay=args.action.endswith('replay')
    path=HERE/'results'/('crosscheck.json' if cross else 'study.json')
    if cross or replay:
        if sha(HERE/'results/study.json')!=args.study_sha256: raise ValueError('external study differs')
    if replay and cross and sha(path)!=args.crosscheck_sha256: raise ValueError('external crosscheck differs')
    if not replay: exclusive(HERE/'results'/('first-crosscheck-attempt.json' if cross else 'first-capture-attempt.json'),vars(args))
    result=compute(args.freeze_sha256,cross)
    if cross:
        result['study_sha256']=args.study_sha256
        result['interval_containment_checks']=compare(load(HERE/'results/study.json'),result)
        result['independent_full_model_implementation']=False
    if replay:
        if path.read_bytes()!=encoded(result): raise ValueError('exact-byte replay differs')
    else: exclusive(path,result)
    print(json.dumps({'status':result['status'],'file':path.name,'sha256':sha(path)}),flush=True)
    if result['status']!='PASS': raise SystemExit(1)


if __name__=='__main__': main()
