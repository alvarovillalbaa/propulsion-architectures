"""Frozen native-map continuous buffer bounds, rational audit and exact replay."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import enclosure as model
import reference


HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/continuous-buffer-energy/1.0.1'
FILES=('README.md','reference.md','protocol.json','inputs.json','source-contract.json','enclosure.py','reference.py','study.py',
       'tests/unit/test_enclosure.py','development.json','deviation.json')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,
                      parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))


def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)


def legacy_module():
    path=OWNER/'src/propulsion_architectures/model.py'
    spec=importlib.util.spec_from_file_location('continuous_buffer_legacy',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def sources():
    contract=load(HERE/'source-contract.json')
    if not {'src/propulsion_architectures/model.py','examples/optimize-buffer.json'}<=set(contract['files']):
        raise ValueError('mandatory native source closure absent')
    for name,meta in contract['files'].items():
        p=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not p.is_relative_to(OWNER):raise ValueError('source escape')
        if sha(p)!=meta['sha256'] or p.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)
    return load(HERE/'protocol.json')


def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze differs')
    frozen=load(HERE/'freeze.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('freeze closure differs')
    for name,h in frozen['files'].items():
        if sha(HERE/name)!=h:raise ValueError('frozen source changed:'+name)
    p=sources();data=load(HERE/'inputs.json')
    if p['version']!=VERSION or p['expected_cases']!=18 or p['fc_fractions']!=[.4,.6,1.] or p['partitions']['refinement_factors']!=[1,4,16,64] or p['partitions']['base_maximum_step_s']!=8:
        raise ValueError('registered partition/case matrix differs')
    if [v['profile_id'] for v in data['profiles']]!=p['profile_ids'] or data['card']['chain']!='hydrogen_fc':
        raise ValueError('registered profiles/card differ')
    original=load(OWNER/'examples/optimize-buffer.json')
    if data['card']!=original['card'] or data['profiles'][0]['mission']!=original['mission']:
        raise ValueError('native card/reference not preserved')
    return p,data


def combine(levels):
    return {key:[str(max(model.D(v['bounds'][key][0]) for v in levels)),
                 str(min(model.D(v['bounds'][key][1]) for v in levels))] for key in levels[0]['bounds']}


def interval_valid(bounds):
    return all(model.D(a)<=model.D(b) for a,b in bounds.values())


def relation(value,bounds,absolute='0.001'):
    x=model.point(value)[0];tol=model.HIGH.add(model.D(absolute),model.HIGH.multiply(x.copy_abs(),model.D('1e-9')))
    lo,hi=map(model.D,bounds)
    if model.HIGH.add(x,tol)<lo:return 'below_interval'
    if model.LOW.subtract(x,tol)>hi:return 'above_interval'
    return 'overlaps_interval_with_guard'


def derived(bounds,legacy):
    relations={key:relation(legacy['energy']['carrier_input_J' if key=='converter_input_J' else key],bounds[key]) for key in
               ('converter_input_J','buffer_withdrawn_J','carrier_withdrawn_J','heat_J')}
    widths={}
    for key in ('converter_input_J','buffer_withdrawn_J','carrier_withdrawn_J'):
        lo,hi=map(model.D,bounds[key]);mid_lower=model.LOW.divide(model.LOW.add(lo,hi),model.D(2))
        widths[key]=str(model.HIGH.divide(model.HIGH.subtract(hi,lo),max(model.D(1),mid_lower)))
    assessment=relation(legacy['mass_ledger_kg']['buffer'],bounds['required_buffer_mass_kg'],'1e-9')
    return {'legacy_energy_relations':relations,'relative_energy_widths':widths,
            'energy_width_diagnostic':'RESOLVED' if all(model.D(v)<=model.D('.01') for v in widths.values()) else 'UNRESOLVED',
            'legacy_installed_buffer_mass_relation':assessment,
            'legacy_buffer_resource_assessment':'insufficient_under_model' if assessment=='below_interval' else
                'sufficient_for_buffer_resources_under_model' if assessment=='above_interval' else 'indeterminate',
            'global_aircraft_feasibility':'unknown','thermal_temperature_feasibility':'not_assessed'}


def header(freeze):
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
            'evidence_class':'synthetic_fixture','new_measurements':0,'physical_validation':False,
            'global_aircraft_feasibility':'unknown','operating_authority':'none'}


def capture(freeze):
    p,data=checked(freeze);old=legacy_module();rows=[]
    for profile in data['profiles']:
        for fraction in p['fc_fractions']:
            row={'profile_id':profile['profile_id'],'fc_fraction':fraction}
            try:
                legacy=old.evaluate(profile['mission'],data['card'],step_s=30,fc_fraction=fraction)
                if legacy['status']=='unsupported':raise ValueError('legacy source domain unsupported')
                levels=[model.solve(profile['mission'],data['card'],legacy['converter_rating_W'],factor)
                        for factor in p['partitions']['refinement_factors']]
                bounds=combine(levels)
                if not interval_valid(bounds):raise ValueError('empty refinement intersection')
                snapshot={k:legacy[k] for k in ('status','constraints','energy','converter_rating_W','mass_ledger_kg','buffer_available_J','buffer_available_W','buffer_peak_W')}
                row.update(status='PASS',legacy=snapshot,levels=levels,bounds=bounds,**derived(bounds,legacy))
            except Exception as exc:row.update(status='FAIL',retained_failure=type(exc).__name__+':'+str(exc))
            rows.append(row)
        print(json.dumps({'profile_completed':profile['profile_id'],'cases_retained':len(rows)}),flush=True)
    checked(freeze)
    return {**header(freeze),'status':'PASS' if len(rows)==18 and all(r['status']=='PASS' for r in rows) else 'FAIL',
            'rows':rows,'case_count':len(rows),'interpretation':'Continuous interval resource bounds only; no point trajectory,thermal temperature or complete installation decision.'}


def audit(freeze,study_sha):
    p,data=checked(freeze);path=HERE/'results/study.json'
    if sha(path)!=study_sha:raise ValueError('external study hash differs')
    study=load(path)
    if study['status']!='PASS' or study['freeze_sha256']!=freeze:raise ValueError('unaccepted study')
    keys=[(r['profile_id'],r['fc_fraction']) for r in study['rows']]
    if len(keys)!=18 or len(set(keys))!=18:raise ValueError('case identities incomplete')
    observed=dict(zip(keys,study['rows']));checks=0;endpoint_checks=0;cells=0
    for profile in data['profiles']:
        for fraction in p['fc_fractions']:
            actual=observed[(profile['profile_id'],fraction)];references=[]
            for primary,factor in zip(actual['levels'],p['partitions']['refinement_factors']):
                ref=reference.solve(profile['mission'],data['card'],actual['legacy']['converter_rating_W'],factor);references.append(ref)
                if primary['cells']!=ref['cells'] or primary['factor']!=factor:raise ValueError('partition identity differs')
                cells+=ref['cells']
                for key,(lo,hi) in ref['bounds'].items():
                    a,b=map(model.D,primary['bounds'][key])
                    if a>model.D(lo) or b<model.D(hi):raise ValueError('rational enclosure not contained:'+str((profile['profile_id'],fraction,factor,key)))
                    checks+=1;endpoint_checks+=2
            expected=combine(references)
            for key,(lo,hi) in expected.items():
                a,b=map(model.D,actual['bounds'][key])
                if a>model.D(lo) or b<model.D(hi):raise ValueError('rational intersection not contained:'+key)
                checks+=1;endpoint_checks+=2
            if combine(actual['levels'])!=actual['bounds']:raise ValueError('primary level intersection differs')
            for key,value in derived(actual['bounds'],actual['legacy']).items():
                if actual[key]!=value:raise ValueError('derived assessment differs:'+key)
        print(json.dumps({'profile_audited':profile['profile_id'],'interval_containments':checks}),flush=True)
    if checks!=990 or endpoint_checks!=1980:raise ValueError('audit coverage incomplete:'+str(checks))
    checked(freeze)
    return {**header(freeze),'status':'PASS','study_sha256':study_sha,'case_count':18,'level_rows':72,
            'interval_containment_checks':checks,'endpoint_containment_checks':endpoint_checks,
            'exact_rational_local_cells':cells,'reference_accumulation_precision':80,
            'primary_numeric_code_imported_by_reference':False,'shared_derivation_and_source_parser':True}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    parser.add_argument('--freeze-sha256');parser.add_argument('--study-sha256');parser.add_argument('--audit-sha256');args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(args.freeze_sha256);is_audit=args.action in ('audit','audit-replay');replay=args.action in ('replay','audit-replay')
    path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if replay:
        if sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256):raise ValueError('external replay hash differs')
    else:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),
                   {'action':args.action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
    result=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256)
    if replay:
        if path.read_bytes()!=encoded(result):raise ValueError('exact-byte replay differs')
    else:exclusive(path,result)
    print(json.dumps({'status':result['status'],'file':path.name,'sha256':sha(path)}),flush=True)
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
