"""Exclusive frozen quasistatic prestress study and cross-runtime replay."""
import argparse
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/prestressed-torsion/1.0.1'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json',
       'arithmetic.py','solver.py','reference.py','audit.py','study.py','tests/unit/test_prestress.py')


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
def exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(obj)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)


def sources():
    for n,v in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(n)
        if rel.is_absolute() or not rel.parts or '..' in rel.parts or rel.parts[0]!='successors':raise ValueError('unconfined source')
        path=(OWNER/rel).resolve()
        if not path.is_relative_to(OWNER):raise ValueError('source escape')
        raw=path.read_bytes()
        if len(raw)!=v['bytes'] or sha(raw)!=v['sha256']:raise ValueError('upstream drift:'+n)
    prior=OWNER/'successors/spinning-torsion-v1/results/study.json';audit=load((prior.parent/'independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(prior.read_bytes()) or audit['enclosed_model_cases']!=36:raise ValueError('isolated parent not admitted')
    card=load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes())
    old=load((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes())
    return card,load((HERE/'protocol.json').read_bytes()),next(v for v in old['sections'] if v['terms']==128),audit['reference_cases']


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,h in f['files'].items():
        if sha((HERE/n).read_bytes())!=h:raise ValueError('frozen local drift:'+n)
    return sources()


def build(digest):
    import reference as r
    import solver
    card,p,section,parent=checked(digest);cases=[]
    for nu in p['poisson_ratios']:
        for rpm in p['rotation_RPM']:
            for pitch in p['root_pitch_over_pi']:
                try:
                    par=r.parameters(card,section,nu,rpm,pitch);mid=lambda x:(float(x.lo)+float(x.hi))/2
                    meshes=[solver.solve(mid(par['eta']),float(F(pitch))*math.pi,float(par['ratio']),float(par['root']),mid(par['cubic']),n,mid(par['scale']),p['primary_eigen_RK4_steps']) for n in p['profile_elements']]
                    row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,parameters={k:par[k].dump() for k in ['eta','scale','beta','cubic','prestrain_factor']},meshes=meshes)
                except Exception as exc:row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,retained_failure=type(exc).__name__+':'+str(exc))
                cases.append(row);print(nu,rpm,pitch,'captured' if 'meshes' in row else row['retained_failure'],file=sys.stderr,flush=True)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),cases=cases,
                empirical_validation=False,material_parameters_identified=False,coupled_spinning_blade_model=False,
                axial_dynamic_model=False,physical_operating_points_admitted=False,control_authority='none',proof_limits=p['limits'])


def audit(digest,study_sha):
    import audit as a
    card,p,sec,parents=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report binding differs')
    out=a.check(report,card,sec,p,parents,True);checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for k in ['freeze','study','audit']:p.add_argument('--'+k+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif a.action in ('capture','audit'):
        _,pr,_,_=checked(a.freeze_sha256)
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
