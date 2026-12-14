"""Frozen continuous coolant study, independent containment and exact replay."""

import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import thermal as model
import reference


HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=HERE.parent/'continuous-buffer-energy-v1.0.1'
VERSION='ae03/continuous-coolant/1.0.0'
FILES=('README.md','reference.md','protocol.json','inputs.json','source-contract.json','thermal.py','reference.py','study.py',
       'tests/unit/test_thermal.py','development.json','deviation.json')
CONDITIONS=('source_ambient','hot_320K')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    def pairs(items):
        value={}
        for key,item in items:
            if key in value:raise ValueError('duplicate JSON key')
            value[key]=item
        return value
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)


def sources():
    contract=load(HERE/'source-contract.json')
    required={'src/propulsion_architectures/model.py','successors/continuous-buffer-energy-v1.0.1/results/study.json',
              'successors/continuous-buffer-energy-v1.0.1/results/independent.json','successors/continuous-buffer-energy-v1.0.1/enclosure.py',
              'successors/continuous-buffer-energy-v1.0.1/reference.py'}
    if not required<=set(contract['files']):raise ValueError('mandatory producer source absent')
    for name,meta in contract['files'].items():
        path=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER):raise ValueError('source escape')
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)


def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze differs')
    frozen=load(HERE/'freeze.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('freeze closure differs')
    for name,h in frozen['files'].items():
        if sha(HERE/name)!=h:raise ValueError('frozen source changed:'+name)
    sources();p=load(HERE/'protocol.json');data=load(HERE/'inputs.json');parent=load(PARENT/'inputs.json');producer=load(PARENT/'results/study.json')
    if p['version']!=VERSION or p['expected_conditions']!=36 or p['refinement_factors']!=[1,4,16,64] or p['base_maximum_step_s']!=8:
        raise ValueError('partition/condition registration differs')
    if p['ambient_conditions']!=list(CONDITIONS) or p['fc_fractions']!=[.4,.6,1.] or p['thermal_quantities']!=list(model.QUANTITIES):raise ValueError('registered matrix differs')
    if [v['profile_id'] for v in parent['profiles']]!=p['profile_ids'] or set(data['cooling_design'])!=set(p['profile_ids']):raise ValueError('profile identity differs')
    if producer['status']!='PASS' or sha(PARENT/'results/study.json')!=data['producer_study_sha256']:raise ValueError('unaccepted energy producer')
    if load(PARENT/'results/independent.json')['status']!='PASS':raise ValueError('unaudited energy producer')
    return p,data,parent,producer


def combine(levels):
    result={key:[str(max(model.D(v['bounds'][key][0]) for v in levels)),str(min(model.D(v['bounds'][key][1]) for v in levels))] for key in model.QUANTITIES}
    if any(model.D(lo)>model.D(hi) for lo,hi in result.values()):raise ValueError('empty refinement intersection')
    return result


def derived(bounds,resource,legacy_temperature,maximum_K):
    lo,hi=map(model.D,bounds['maximum_temperature_K']);limit=model.b.point(maximum_K)[0]
    screen='PASS' if hi<=limit else 'FAIL' if lo>limit else 'INDETERMINATE'
    width=model.b.HIGH.subtract(hi,lo);legacy=model.b.point(legacy_temperature)[0];guard=model.D('.000001')
    relation='below_interval' if model.b.HIGH.add(legacy,guard)<lo else 'above_interval' if model.b.LOW.subtract(legacy,guard)>hi else 'overlaps_interval_with_guard'
    compound='FAIL' if screen=='FAIL' or resource=='insufficient_under_model' else 'PASS' if screen=='PASS' and resource=='sufficient_for_buffer_resources_under_model' else 'INDETERMINATE'
    return {'temperature_limit_K':maximum_K,'temperature_screen':screen,'maximum_temperature_width_K':str(width),
            'width_diagnostic':'RESOLVED' if width<=model.D('.05') else 'UNRESOLVED','legacy_temperature_relation':relation,
            'inherited_buffer_resource_assessment':resource,'resource_and_temperature_screen':compound,
            'actual_delivered_temperature':'unknown','global_aircraft_feasibility':'unknown'}


def header(freeze):
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
            'evidence_class':'synthetic_fixture','new_measurements':0,'physical_validation':False,
            'global_aircraft_feasibility':'unknown','operating_authority':'none'}


def capture(freeze):
    p,data,parent,producer=checked(freeze)
    spec=importlib.util.spec_from_file_location('coolant_legacy',OWNER/'src/propulsion_architectures/model.py')
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    energy={(r['profile_id'],r['fc_fraction']):r for r in producer['rows']};rows=[]
    for profile in parent['profiles']:
        design=data['cooling_design'][profile['profile_id']]
        for fraction in p['fc_fractions']:
            base=energy[(profile['profile_id'],fraction)]
            try:
                levels=[model.solve(profile['mission'],parent['card'],base['legacy']['converter_rating_W'],design['capacity_J_K'],design['conductance_W_K'],
                                    factor,source['bounds']['heat_J']) for factor,source in zip(p['refinement_factors'],base['levels'])]
                for name in CONDITIONS:
                    mission=copy.deepcopy(profile['mission'])
                    if name=='hot_320K':
                        for segment in mission['segments']:segment['temperature_K']=320
                    legacy=old.evaluate(mission,parent['card'],step_s=30,fc_fraction=fraction)
                    if legacy['status']=='unsupported' or legacy['converter_rating_W']!=base['legacy']['converter_rating_W'] or legacy['mass_ledger_kg']['cooling']!=design['cooling_mass_kg']:
                        raise ValueError('native coefficient/domain mismatch')
                    condition_levels=[{'factor':v['factor'],'cells':v['cells'],**v['conditions'][name]} for v in levels]
                    bounds=combine(condition_levels)
                    rows.append({'profile_id':profile['profile_id'],'fc_fraction':fraction,'ambient_condition':name,'status':'PASS',
                                 'legacy':{'maximum_coolant_K':legacy['maximum_coolant_K'],'thermal_constraint_present':'coolant_temperature' in legacy['constraints']},
                                 'levels':condition_levels,'bounds':bounds,**derived(bounds,base['legacy_buffer_resource_assessment'],legacy['maximum_coolant_K'],parent['card']['thermal']['maximum_K'])})
            except Exception as exc:
                for name in CONDITIONS:rows.append({'profile_id':profile['profile_id'],'fc_fraction':fraction,'ambient_condition':name,'status':'FAIL','retained_failure':type(exc).__name__+':'+str(exc)})
        print(json.dumps({'profile_completed':profile['profile_id'],'conditions_retained':len(rows)}),flush=True)
    checked(freeze)
    return {**header(freeze),'status':'PASS' if len(rows)==36 and all(r['status']=='PASS' for r in rows) else 'FAIL','condition_count':len(rows),'rows':rows,
            'interpretation':'Required-demand model thermal comparisons only; inherited buffer resource limits retained;no complete system or physical qualification.'}


def audit_payload(study,p,data,parent,producer):
    expected={(profile,fraction,name) for profile in p['profile_ids'] for fraction in p['fc_fractions'] for name in CONDITIONS}
    keys=[(r['profile_id'],r['fc_fraction'],r['ambient_condition']) for r in study['rows']]
    if len(keys)!=36 or set(keys)!=expected or study['condition_count']!=36 or study['status']!='PASS':raise ValueError('incomplete accepted conditions')
    observed=dict(zip(keys,study['rows']));energy={(r['profile_id'],r['fc_fraction']):r for r in producer['rows']};checks=cells=0
    for profile in parent['profiles']:
        design=data['cooling_design'][profile['profile_id']]
        for fraction in p['fc_fractions']:
            base=energy[(profile['profile_id'],fraction)];references=[]
            for factor in p['refinement_factors']:
                ref=reference.solve(profile['mission'],parent['card'],base['legacy']['converter_rating_W'],design['capacity_J_K'],design['conductance_W_K'],factor)
                cells+=ref['cells'];references.append(ref)
            for name in CONDITIONS:
                actual=observed[(profile['profile_id'],fraction,name)]
                if actual['status']!='PASS' or len(actual['levels'])!=4:raise ValueError('condition failed or level omitted')
                refs=[]
                for primary,ref,factor in zip(actual['levels'],references,p['refinement_factors']):
                    if primary['factor']!=factor or primary['cells']!=ref['cells'] or set(primary['bounds'])!=set(model.QUANTITIES):raise ValueError('partition/quantity identity differs')
                    target=ref['conditions'][name];refs.append(target)
                    for key,(lo,hi) in target['bounds'].items():
                        a,b=map(model.D,primary['bounds'][key])
                        if a>model.D(lo) or b<model.D(hi):raise ValueError('reference level not contained:'+str((profile['profile_id'],fraction,name,factor,key)))
                        checks+=1
                for key,(lo,hi) in combine(refs).items():
                    a,b=map(model.D,actual['bounds'][key])
                    if a>model.D(lo) or b<model.D(hi):raise ValueError('reference intersection not contained:'+key)
                    checks+=1
                if combine(actual['levels'])!=actual['bounds']:raise ValueError('primary intersection differs')
                for key,value in derived(actual['bounds'],base['legacy_buffer_resource_assessment'],actual['legacy']['maximum_coolant_K'],parent['card']['thermal']['maximum_K']).items():
                    if actual[key]!=value:raise ValueError('derived screen differs:'+key)
        print(json.dumps({'profile_audited':profile['profile_id'],'interval_containments':checks}),flush=True)
    if checks!=1080 or cells!=156060:raise ValueError('audit coverage differs')
    return {'condition_count':36,'level_condition_rows':144,'interval_containment_checks':checks,'endpoint_containment_checks':2*checks,
            'exact_rational_local_cells':cells,'thermal_cell_updates':2*cells,'reference_precision':80,
            'primary_numeric_code_imported_by_reference':False,'shared_power_derivation_and_source_parser':True}


def audit(freeze,study_sha):
    p,data,parent,producer=checked(freeze);path=HERE/'results/study.json'
    if sha(path)!=study_sha:raise ValueError('external study differs')
    study=load(path)
    if study['freeze_sha256']!=freeze:raise ValueError('study freeze differs')
    result=audit_payload(study,p,data,parent,producer);checked(freeze)
    return {**header(freeze),'status':'PASS','study_sha256':study_sha,**result}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    parser.add_argument('--freeze-sha256');parser.add_argument('--study-sha256');parser.add_argument('--audit-sha256');args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(args.freeze_sha256);is_audit=args.action in ('audit','audit-replay');replay=args.action in ('replay','audit-replay')
    path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if replay:
        if sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256):raise ValueError('external replay differs')
    else:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),{'action':args.action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
    result=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256)
    if replay:
        if path.read_bytes()!=encoded(result):raise ValueError('exact-byte replay differs')
    else:exclusive(path,result)
    print(json.dumps({'status':result['status'],'file':path.name,'sha256':sha(path)}),flush=True)
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
