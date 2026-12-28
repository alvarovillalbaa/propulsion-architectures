"""Exclusive axial-inertia successor capture and exact replay."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/axial-torsion/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json',
       'upstream.py','dynamics.py','reference.py','audit.py','study.py','tests/unit/test_dynamics.py')


def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def constant(x):raise ValueError('nonfinite JSON:'+x)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(p,d):
    p.parent.mkdir(parents=True,exist_ok=True);raw=encoded(d)
    with p.open('xb') as f:f.write(raw)
    return sha(raw)


def sources():
    for n,v in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(n)
        if rel.is_absolute() or not rel.parts or '..' in rel.parts or rel.parts[0]!='successors':raise ValueError('unconfined source')
        path=(OWNER/rel).resolve()
        if not path.is_relative_to(OWNER):raise ValueError('source escape')
        raw=path.read_bytes()
        if len(raw)!=v['bytes'] or sha(raw)!=v['sha256']:raise ValueError('upstream drift:'+n)
    base=OWNER/'successors/prestressed-torsion-v1.0.1/results';raw=(base/'study.json').read_bytes();primary=load(raw);audit=load((base/'independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(raw) or audit['enclosed_model_cases']!=36:raise ValueError('parent not admitted')
    parents=[]
    for a,b in zip(primary['cases'],audit['reference_cases']):
        if any(a[k]!=b[k] for k in ['nu','rpm','root_pitch_over_pi']):raise ValueError('parent pairing differs')
        parents.append({**b,'source_profile':a['meshes'][-1]['profile']})
    section=next(v for v in load((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes())['sections'] if v['terms']==128)
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),section,parents,sha(raw)


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,v in f['files'].items():
        if sha((HERE/n).read_bytes())!=v:raise ValueError('frozen local drift:'+n)
    return sources()


def build(digest):
    import dynamics as d
    from upstream import parameters
    card,p,section,parents,parent_sha=checked(digest);cases=[]
    for parent in parents:
        nu,rpm,pitch=(parent[k] for k in ['nu','rpm','root_pitch_over_pi'])
        try:
            par=parameters(card,section,nu,rpm,pitch);mid=lambda x:(float(x.lo)+float(x.hi))/2
            field=d.Coefficients(parent['source_profile'],mid(par['eta']),float(par['ratio']),float(par['root']),mid(par['cubic']),mid(par['chi']),float(par['d']))
            maximum=p['basis_orders'][-1];K,Q=d.assemble(field,maximum,p['primary_Simpson_cells']);spaces=[]
            for m in p['basis_orders']:
                a,b=d.subspace(K,Q,m,maximum);spaces.append(d.solve(a,b,m))
            params={k:par[k].dump() for k in ['eta','scale','cubic','chi']};params['d_exact']=str(par['d'])
            row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,parameters=params,spaces=spaces)
        except Exception as exc:row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,retained_failure=type(exc).__name__+':'+str(exc))
        cases.append(row);print(nu,rpm,pitch,'captured' if 'spaces' in row else row['retained_failure'],file=sys.stderr,flush=True)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),parent_study_sha256=parent_sha,cases=cases,
                axial_inertia_retained=True,reference_load_feedback_retained=False,full_rotor_model=False,empirical_validation=False,
                material_parameters_identified=False,physical_operating_points_admitted=False,control_authority='none',proof_limits=p['limits'])


def audit(digest,study_sha):
    import audit as a
    card,p,section,parents,parent_sha=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()) or report['parent_study_sha256']!=parent_sha:raise ValueError('report binding differs')
    out=a.check(report,card,section,p,parents,True);checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for k in ['freeze','study','audit']:p.add_argument('--'+k+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif a.action in ('capture','audit'):
        _,pr,_,_,_=checked(a.freeze_sha256)
        exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),dict(action=a.action,freeze_sha256=a.freeze_sha256,study_sha256=a.study_sha256))
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out))
        if len(encoded(out))>pr['maximum_report_bytes']:raise ValueError('registered cap exceeded;first result retained')
        return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
