"""Pinned producer handoff, exclusive first captures and exact read-only replay."""
import argparse
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORKSPACE=HERE.parents[2]
VERSION='ae03/cubic-pressure-conditioning/1.0.0'
PRODUCER='storage-density/successors/cubic-gas-thermodynamics-v1/'
LEGACY='propulsion-architectures/successors/pressure-conditioning-v1/'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json',
       'conditioning.py','independent.py','study.py','tests/unit/test_conditioning.py')


def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(raw):
    def unique(pairs):
        result={}
        for k,v in pairs:
            if k in result:raise ValueError('duplicate JSON key')
            result[k]=v
        return result
    def refuse(_):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)


def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>2097152:raise ValueError('report budget exceeded')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    return sha(raw)


def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,record in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or p.parts[0] not in ('storage-density','propulsion-architectures'):
            raise ValueError('source path outside declared owners')
        target=(WORKSPACE/p).resolve()
        if not target.is_relative_to(WORKSPACE.resolve()):raise ValueError('source escape')
        raw=target.read_bytes()
        if sha(raw)!=record['sha256'] or len(raw)!=record['bytes']:raise ValueError('source drift: '+rel)
    required=(PRODUCER+'results/study.json',PRODUCER+'freeze.json',PRODUCER+'results/independent.json',
              PRODUCER+'parameters.json',LEGACY+'pressure_conditioning.py',LEGACY+'results/study.json',
              'storage-density/successors/gas-thermodynamics-v1/reference.json')
    if not set(required).issubset(contract['files']):raise ValueError('source closure incomplete')
    freeze=load((WORKSPACE/(PRODUCER+'freeze.json')).read_bytes())
    for rel,h in freeze['files'].items():
        if contract['files'][PRODUCER+rel]['sha256']!=h:raise ValueError('producer source freeze differs')
    report=load((WORKSPACE/(PRODUCER+'results/study.json')).read_bytes())
    audit=load((WORKSPACE/(PRODUCER+'results/independent.json')).read_bytes())
    if report['version']!='en02/cubic-gas-thermodynamics/1.0.0' or report['freeze_sha256']!=sha((WORKSPACE/(PRODUCER+'freeze.json')).read_bytes()):
        raise ValueError('producer identity differs')
    if audit['status']!='PASS' or audit['errors'] or audit['study_sha256']!=sha((WORKSPACE/(PRODUCER+'results/study.json')).read_bytes()):
        raise ValueError('producer audit binding differs')
    if report['case_count']!=18 or [x['case_id'] for x in report['cases']]!=contract['case_order']:
        raise ValueError('producer denominator or schedule differs')
    if report['empirical_validation'] is not False or report['control_authority']!='none' or report['source_cases_reused'] is not True:
        raise ValueError('producer evidence boundary differs')
    for row in report['cases']:
        if row['empirical_validation'] is not False or row['control_authority']!='none' or len(row['species'])!=3:
            raise ValueError('producer row not admitted')
    parameters=load((WORKSPACE/(PRODUCER+'parameters.json')).read_bytes())
    nist=load((WORKSPACE/'storage-density/successors/gas-thermodynamics-v1/reference.json').read_bytes())
    if parameters['R_J_mol_K']!=nist['constants']['R_J_mol_K'] or parameters['volume_translation_m3_mol']!='0':
        raise ValueError('incoherent EOS/chemical convention')
    masses={name:x['molar_mass_g_mol'] for name,x in nist['species'].items()}
    if masses!={'H2_g':'2.01588','O2_g':'31.99880','H2O_g':'18.01528'}:
        raise ValueError('reactive mass convention differs')
    ideal=load((WORKSPACE/(LEGACY+'results/study.json')).read_bytes())
    if ideal['completed_cases']!=36 or ideal['failed_cases']!=0 or len(ideal['rows'])!=36:
        raise ValueError('old ideal comparison denominator differs')
    return contract,report,parameters,nist,ideal


def checked(freeze_sha):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=freeze_sha:raise ValueError('consumer freeze digest differs')
    freeze=load(raw)
    if freeze['version']!=VERSION or set(freeze['files'])!=set(FILES):raise ValueError('consumer freeze closure differs')
    for rel,h in freeze['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen consumer drift: '+rel)
    return sources()


def build(freeze_sha):
    import conditioning
    contract,producer,_,_,ideal=checked(freeze_sha)
    references={x['temperature_K']:x for x in producer['cases'] if x['case_id'].endswith('-reference')}
    old={x['case_id']:x for x in ideal['rows']}
    rows=[]
    for source in producer['cases']:
        for profile in ('reversible','lossy'):
            case_id=source['case_id']+'-'+profile
            try:
                row=conditioning.evaluate(source,references[source['temperature_K']],profile)
                with localcontext(conditioning.context()):
                    previous=old[case_id]['result']['work_heat_entropy']['net_available_work_J_mol']
                    row['old_ideal_net_available_work_J']=previous
                    row['net_PR_minus_old_ideal_J']=conditioning.text(D(row['ledger']['net_available_work_J'])-D(previous))
            except Exception as e:
                row={'case_id':case_id,'producer_case_id':source['case_id'],'work_profile':profile,
                     'retained_failure':type(e).__name__+': '+str(e)}
            rows.append(row)
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'producer_study_sha256':contract['files'][PRODUCER+'results/study.json']['sha256'],
            'case_count':36,'cases':rows,'source_conditions_reused':True,'independent_physical_confirmation':False,
            'units':{'energy':'J/mol H2 consumed','entropy':'J/(mol H2 K)','pressure':'Pa','temperature':'K'},
            'boundary':'Separate pure H2/O2 feeds at common T,100000Pa; pure water product returned to same T,100000Pa; reactor and conditioning included',
            'limits':['PR model-form reference only; no empirical accuracy or measured efficiencies',
                      'No air mixture, dissociation, kinetics, temperature preparation, cryogenics, tank or installed hardware',
                      'Reversible pressure cancellation is a state-function identity, not independent physical confirmation'],
            'empirical_validation':False,'control_authority':'none'}


def audit(freeze_sha,study_sha):
    import independent
    _,producer,parameters,nist,ideal=checked(freeze_sha)
    raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=freeze_sha or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()) or report['producer_study_sha256']!=sha((WORKSPACE/(PRODUCER+'results/study.json')).read_bytes()):
        raise ValueError('consumer report binding differs')
    protocol=load((HERE/'protocol.json').read_bytes())
    outcome=independent.check(report,producer,parameters,nist,ideal,protocol['numerical_tolerance'],protocol['primary_closure_absolute_tolerance'])
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**outcome}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=('seal','capture','replay','audit','audit-replay'))
    p.add_argument('--freeze-sha256');p.add_argument('--study-sha256');p.add_argument('--audit-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('cannot seal after first claim or outcome')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action=='capture':
        checked(a.freeze_sha256)
        exclusive(HERE/'results/first-attempt.json',{'version':VERSION,'freeze_sha256':a.freeze_sha256,'scheduled_cases':36})
        print(exclusive(HERE/'results/study.json',build(a.freeze_sha256)))
    elif a.action=='replay':
        raw=(HERE/'results/study.json').read_bytes()
        if sha(raw)!=a.study_sha256 or raw!=encoded(build(a.freeze_sha256)):raise ValueError('primary first bytes differ')
        print('PASS exact primary report bytes '+sha(raw))
    elif a.action=='audit':
        checked(a.freeze_sha256)
        exclusive(HERE/'results/first-audit-attempt.json',{'study_sha256':a.study_sha256,'freeze_sha256':a.freeze_sha256})
        result=audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/'results/independent.json',result))
        return 0 if result['status']=='PASS' else 1
    else:
        raw=(HERE/'results/independent.json').read_bytes()
        if sha(raw)!=a.audit_sha256 or raw!=encoded(audit(a.freeze_sha256,a.study_sha256)):raise ValueError('independent first bytes differ')
        print('PASS exact independent report bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
