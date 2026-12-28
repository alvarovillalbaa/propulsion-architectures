"""Frozen exclusive displaced-radius study and byte-exact read-only replay."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/centrifugal-feedback/1.0.2'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','upstream.py','feedback.py','bounds.py','control.py','audit.py','study.py','tests/unit/test_feedback.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def fail(x):raise ValueError('nonfinite JSON:'+x)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=fail)
def encoded(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(p,d):
    p.parent.mkdir(parents=True,exist_ok=True);raw=encoded(d)
    with p.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    for n,v in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(n);path=(OWNER/rel).resolve()
        if rel.is_absolute() or '..' in rel.parts or rel.parts[0]!='successors' or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        raw=path.read_bytes()
        if len(raw)!=v['bytes'] or sha(raw)!=v['sha256']:raise ValueError('upstream drift:'+n)
    base=OWNER/'successors/axial-torsion-v1/results';raw=(base/'study.json').read_bytes();old=load(raw);audit=load((base/'independent.json').read_bytes())
    static=load((OWNER/'successors/prestressed-torsion-v1.0.1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(raw) or audit['continuum_first_ratio_cases']!=36 or static['status']!='PASS':raise ValueError('parent not admitted')
    parents=[]
    for a,b,c in zip(old['cases'],audit['reference_cases'],static['reference_cases']):
        if any(a[k]!=b[k] or a[k]!=c[k] for k in ('nu','rpm','root_pitch_over_pi')):raise ValueError('parent pairing')
        parents.append({**{k:a[k] for k in ('nu','rpm','root_pitch_over_pi')},'finite_spaces':b['spaces'],'finite_primary':a['spaces'],'static':c})
    section=next(v for v in load((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes())['sections'] if v['terms']==128)
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),section,parents,sha(raw)
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    d=load(raw)
    if d['version']!=VERSION or set(d['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,h in d['files'].items():
        if sha((HERE/n).read_bytes())!=h:raise ValueError('local frozen drift:'+n)
    return sources()
def build(digest):
    import bounds,feedback
    from upstream import parameters
    card,p,section,parents,parent_sha=checked(digest);cases=[]
    for parent in parents:
        k=tuple(parent[x] for x in ('nu','rpm','root_pitch_over_pi'));row=dict(zip(('nu','rpm','root_pitch_over_pi'),k))
        try:
            par=bounds.parameters(parameters(card,section,*k));mid=lambda x:(float(x.lo)+float(x.hi))/2
            args=[mid(par[x]) for x in ('kappa','eta','chi')]+[float(par['d']),mid(par['cubic']),float(par['root']),mid(par['beta'])]
            constant=par['eta'].hi==0 or F(k[2]) in (0,F(1,2))
            meshes=[feedback.solve(*args,n,p['maximum_static_iterations'],float(p['static_iteration_tolerance']),constant) for n in p['static_meshes']]
            fine=meshes[-1];field=feedback.Field(fine['extension_profile'],fine['pitch_profile'],*args[:6],constant)
            maximum=p['basis_orders'][-1];K=feedback.matrix(field,maximum,p['primary_Simpson_cells'])
            spaces=[feedback.spectra(feedback.subspace(K,m,maximum),m) for m in p['basis_orders']]
            params={n:par[n].dump() for n in ('kappa','eta','chi','cubic','scale','beta')};params.update(d_exact=str(par['d']),root_exact=str(par['root']))
            row.update(parameters=params,meshes=meshes,spaces=spaces)
        except Exception as exc:row['retained_failure']=type(exc).__name__+':'+str(exc)
        cases.append(row);print(*k,'captured' if 'spaces' in row else row['retained_failure'],file=sys.stderr,flush=True)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),parent_study_sha256=parent_sha,cases=cases,axial_inertia_retained=True,reference_load_feedback_retained=True,axial_spin_tangent_retained=True,full_rotor_model=False,empirical_validation=False,material_parameters_identified=False,physical_operating_points_admitted=False,higher_continuum_point_eigenfrequencies_certified=False,control_authority='none',proof_limits=p['limits'])
def audit(digest,study_sha):
    import audit as a
    card,p,section,parents,parent_sha=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()) or report['parent_study_sha256']!=parent_sha:raise ValueError('report binding differs')
    out=a.check(report,card,section,p,parents,True);checked(digest);return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)
def main():
    args=argparse.ArgumentParser();args.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for k in ('freeze','study','audit'):args.add_argument('--'+k+'-sha256')
    a=args.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif a.action in ('capture','audit'):
        _,p,_,_,_=checked(a.freeze_sha256)
        exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),dict(action=a.action,freeze_sha256=a.freeze_sha256,study_sha256=a.study_sha256))
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out))
        if len(encoded(out))>p['maximum_report_bytes']:raise ValueError('registered report cap exceeded;first result retained')
        return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())

