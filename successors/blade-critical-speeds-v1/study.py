"""Sealed continuous-speed crossing study, first captures and read-only replay."""
import argparse
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
PARENT='successors/blade-modes-v1/'
CARD='successors/centrifugal-stiffening-v1/card.json'
VERSION='ae03/blade-critical-speeds/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json',
       'critical.py','reference_solver.py','audit.py','study.py','tests/unit/test_critical.py')


def sha(raw):return hashlib.sha256(raw).hexdigest()


def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.50E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def load(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def refuse(_):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)


def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>2097152:raise ValueError('bounded report exceeded; claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    return sha(raw)


def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,r in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0] not in ('successors','docs'):
            raise ValueError('unconfined owner source path')
        target=(OWNER/p).resolve()
        if not target.is_relative_to(OWNER):raise ValueError('source escape')
        raw=target.read_bytes()
        if sha(raw)!=r['sha256'] or len(raw)!=r['bytes']:raise ValueError('source drift: '+rel)
    freeze=load((OWNER/(PARENT+'freeze.json')).read_bytes())
    for rel,h in freeze['files'].items():
        if contract['files'][PARENT+rel]['sha256']!=h:raise ValueError('modal source closure differs')
    prior=load((OWNER/(PARENT+'results/study.json')).read_bytes())
    prior_audit=load((OWNER/(PARENT+'results/independent.json')).read_bytes())
    if prior['version']!='ae03/blade-modes/1.0.0' or prior_audit['status']!='PASS' or prior_audit['study_sha256']!=sha((OWNER/(PARENT+'results/study.json')).read_bytes()):
        raise ValueError('modal producer/audit differs')
    card=load((OWNER/CARD).read_bytes())
    if sha((OWNER/CARD).read_bytes())!='619cde67a6eb511deab250d7f9a4db67cfd083349fb5445e8c1f15d66d760db6':raise ValueError('source card differs')
    return card,load((HERE/'protocol.json').read_bytes()),prior


def checked(freeze_sha):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=freeze_sha:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('local source closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen local source drift: '+rel)
    return sources()


def build(freeze_sha):
    import critical
    card,protocol,prior=checked(freeze_sha);old=critical.parent();parameters=old.parameters(card,protocol['max_rpm'])
    cases=[]
    for h in protocol['harmonics']:
        for n in protocol['elements']:
            try:
                if not parameters['model_regime_admitted']:raise ValueError('outside parent authored model regime')
                row=critical.solve(parameters['eta'],parameters['kappa'],n,h,parameters['omega_scale'])
                with localcontext(critical.context()):
                    for root in row['roots']:
                        rpm=D(root['rpm'])
                        root['previous_grid_interval']=next((x['rpm_interval'] for x in prior['harmonic_crossing_intervals'] if x['harmonic']==h and x['rank']==root['rank'] and D(x['rpm_interval'][0])<=rpm<=D(x['rpm_interval'][1])),None)
                cases.append(row)
            except Exception as e:cases.append({'harmonic':h,'elements':n,'retained_failure':type(e).__name__+': '+str(e)})
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'parent_grid_study_sha256':sha((OWNER/(PARENT+'results/study.json')).read_bytes()),
            'scheduled_FE_cases':9,'cases':cases,'max_rpm':protocol['max_rpm'],
            'units':{'speed':'RPM','frequency':'Hz','kappa':'dimensionless','shape':'dimensionless arbitrary amplitude'},
            'continuum_completeness_certified':False,'physical_feasibility':'not_established',
            'empirical_validation':False,'control_authority':'none',
            'limits':['Numerically verified full-range root count in declared finite bases only; no continuum completeness proof.',
                      'Negative dynamic-stiffness inertia is a spectral count, not structural instability.',
                      'Unloaded straight-beam assumptions and partial material/geometry source retained.',
                      'Uniform/triangular load overlaps are mathematical projections, no measured harmonic forcing or response amplitude.',
                      'No damping,forced response,physical resonance/fatigue,rotor or safe-operation qualification.']}


def audit(freeze_sha,study_sha):
    import audit as checker
    card,protocol,prior=checked(freeze_sha);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=freeze_sha or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()) or report['parent_grid_study_sha256']!=sha((OWNER/(PARENT+'results/study.json')).read_bytes()):
        raise ValueError('report identity/source differs')
    out=checker.check(report,card,protocol,prior);checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**out}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','replay','audit','audit-replay'))
    p.add_argument('--freeze-sha256');p.add_argument('--study-sha256');p.add_argument('--audit-sha256');a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('claim/outcome already exists; cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action=='capture':
        checked(a.freeze_sha256);exclusive(HERE/'results/first-attempt.json',{'freeze_sha256':a.freeze_sha256,'scheduled_cases':9})
        print(exclusive(HERE/'results/study.json',build(a.freeze_sha256)))
    elif a.action=='replay':
        raw=(HERE/'results/study.json').read_bytes()
        if sha(raw)!=a.study_sha256 or raw!=encoded(build(a.freeze_sha256)):raise ValueError('first primary bytes differ')
        print('PASS exact primary bytes '+sha(raw))
    elif a.action=='audit':
        checked(a.freeze_sha256);exclusive(HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/'results/independent.json',out));return 0 if out['status']=='PASS' else 1
    else:
        raw=(HERE/'results/independent.json').read_bytes()
        if sha(raw)!=a.audit_sha256 or raw!=encoded(audit(a.freeze_sha256,a.study_sha256)):raise ValueError('first independent bytes differ')
        print('PASS exact independent bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
