"""Exclusive frozen source capture, readback and exact replay."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/spinning-torsion/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json',
       'intervals.py','spin.py','reference.py','audit.py','study.py','tests/unit/test_spin.py')


def sha(raw):return hashlib.sha256(raw).hexdigest()


def load(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    def constant(s):raise ValueError('non-finite JSON:'+s)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)


def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(obj)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)


def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for n,b in contract['files'].items():
        p=Path(n)
        if p.is_absolute() or '..' in p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        path=(OWNER/p).resolve()
        if not path.is_relative_to(OWNER):raise ValueError('source escape')
        raw=path.read_bytes()
        if len(raw)!=b['bytes'] or sha(raw)!=b['sha256']:raise ValueError('source drift:'+n)
    parent=load((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes())
    audit=load((OWNER/'successors/torsion-observation-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes()):raise ValueError('parent torsion audit not admitted')
    sec=next(v for v in parent['sections'] if v['terms']==128)
    if parent['empirical_validation'] is not False or not sec['J_lower_exact']:raise ValueError('parent scope differs')
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),sec


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,h in f['files'].items():
        if sha((HERE/n).read_bytes())!=h:raise ValueError('frozen local drift:'+n)
    return sources()


def build(digest):
    import spin
    import reference as r
    card,p,sec=checked(digest);cases=[]
    for nu in p['poisson_ratios']:
        for rpm in p['rotation_RPM']:
            for pitch in p['root_pitch_over_pi']:
                par=r.params(card,sec,nu,rpm,pitch)
                eta=(float(par['eta'].lo)+float(par['eta'].hi))/2
                scale=(float(par['scale'].lo)+float(par['scale'].hi))/2
                from fractions import Fraction
                beta=float(Fraction(pitch))*math.pi
                try:
                    meshes=[spin.solve(eta,beta,n,scale,p['primary_eigen_RK4_steps']) for n in p['profile_elements']]
                    row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,parameters={k:par[k].dump() for k in ['eta','beta','scale']},meshes=meshes)
                except Exception as exc:row=dict(nu=nu,rpm=rpm,root_pitch_over_pi=pitch,retained_failure=type(exc).__name__+':'+str(exc))
                cases.append(row)
                print(nu,rpm,pitch,'captured' if 'meshes' in row else row['retained_failure'],file=sys.stderr,flush=True)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),cases=cases,
                empirical_validation=False,material_parameters_identified=False,coupled_spinning_blade_model=False,control_authority='none',proof_limits=p['limits'])


def audit(digest,study_sha):
    import audit as a
    card,p,sec=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first-study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report binding differs')
    out=a.check(report,card,sec,p);checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    args=p.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif args.action in ('capture','audit'):
        _,protocol,_=checked(args.freeze_sha256)
        exclusive(HERE/('results/first-attempt.json' if args.action=='capture' else 'results/first-audit-attempt.json'),dict(action=args.action,freeze_sha256=args.freeze_sha256,study_sha256=args.study_sha256))
        out=build(args.freeze_sha256) if args.action=='capture' else audit(args.freeze_sha256,args.study_sha256)
        raw=encoded(out);print(exclusive(HERE/('results/study.json' if args.action=='capture' else 'results/independent.json'),out))
        if len(raw)>protocol['maximum_report_bytes']:raise ValueError('registered report cap exceeded;first result retained')
        return int(args.action=='audit' and out['status']!='PASS')
    else:
        path=HERE/('results/study.json' if args.action=='replay' else 'results/independent.json');raw=path.read_bytes()
        if sha(raw)!=(args.study_sha256 if args.action=='replay' else args.audit_sha256):raise ValueError('first-output bytes differ')
        out=build(args.freeze_sha256) if args.action=='replay' else audit(args.freeze_sha256,args.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+args.action+' '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
