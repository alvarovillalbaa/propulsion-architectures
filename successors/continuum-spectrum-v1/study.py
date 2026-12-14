"""Exclusive continuum proof capture on pinned,already exposed model states."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='ae03/continuum-spectrum/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','upstream.py','spectrum.py','control.py','audit.py','study.py','tests/unit/test_spectrum.py')
KEYS=('nu','rpm','root_pitch_over_pi')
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
    source={};digests={}
    for name in ['prestressed-torsion-v1.0.1','axial-torsion-v1','centrifugal-feedback-v1.0.2']:
        base=OWNER/'successors'/name/'results';raw=(base/'study.json').read_bytes();a=load((base/'independent.json').read_bytes())
        if a['status']!='PASS' or a['study_sha256']!=sha(raw):raise ValueError('parent not admitted:'+name)
        source[name]=(load(raw),a);digests[name]={'study_sha256':sha(raw),'audit_sha256':sha((base/'independent.json').read_bytes())}
    static,old=source['prestressed-torsion-v1.0.1'];axial,_=source['axial-torsion-v1'];new,newaudit=source['centrifugal-feedback-v1.0.2'];pairs=[]
    for ps,pa,po,pn,an in zip(static['cases'],axial['cases'],old['reference_cases'],new['cases'],newaudit['reference_cases']):
        key=tuple(ps[k] for k in KEYS)
        if any(tuple(v[k] for k in KEYS)!=key for v in [pa,po,pn,an]):raise ValueError('source pairing differs')
        reference={'pitch_profile':ps['meshes'][-1]['profile'],'pitch_error_upper':po['continuum_model_proof']['equilibrium']['uniform_profile_error_upper_rad'],'root':pa['spaces'][-1]['coupled_roots'][0]}
        feedback={'pitch_profile':pn['meshes'][-1]['pitch_profile'],'extension_profile':pn['meshes'][-1]['extension_profile'],'pitch_error_upper':an['equilibrium']['uniform_pitch_error_upper_rad'],'extension_error_upper':an['equilibrium']['uniform_extension_error_upper'],'root_strain_upper':an['consequences']['root_mean_fiber_strain_interval'][1],'root':pn['spaces'][-1]['coupled_roots'][0]}
        pairs.append({**dict(zip(KEYS,key)),'reference':reference,'feedback':feedback,'source_static_screen':an['consequences']['authored_strain_screen']})
    section=next(v for v in load((OWNER/'successors/torsion-observation-v1/results/study.json').read_bytes())['sections'] if v['terms']==128)
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),section,pairs,digests
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for n,h in f['files'].items():
        if sha((HERE/n).read_bytes())!=h:raise ValueError('local frozen drift:'+n)
    return sources()
def prove_model(par,pitch,mode,source,p):
    import spectrum
    root=source['root'];vec=root['vector'];order=p['trial_order_per_field']
    if len(vec)!=2*order:raise ValueError('source trial dimension differs')
    field=spectrum.Field(par,pitch,mode,source);proofs=[]
    for cells in p['proof_midpoint_cells']:
        proof=spectrum.zero_spin(par,cells) if par['kappa'].hi==0 else spectrum.enclose(field,vec[:order],vec[order:],root['lambda_numerical'],cells)
        proofs.append(proof)
    lo=max(F(v['lambda_interval'][0]) for v in proofs);hi=min(F(v['lambda_interval'][1]) for v in proofs)
    if lo>hi:raise ValueError('continuous refinement enclosures disjoint')
    from upstream import I,PI
    frequency=(par['scale']*I(lo,hi)).sqrt()/(2*PI)
    return {'model':mode,'refinements':proofs,'lambda_interval':[str(lo),str(hi)],'frequency_interval_Hz':frequency.dump(),'static_background_reused':True,'new_static_solves':0}
def pairing(par,models):
    from upstream import I
    if par['kappa'].hi==0:return ['1','1'],'EXACT_ZERO_SPIN_CONTINUUM'
    old=models['reference']['lambda_interval'];new=models['feedback']['lambda_interval']
    ratio=[str((I(new[0])/I(old[1])).sqrt().lo),str((I(new[1])/I(old[0])).sqrt().hi)]
    status='RESOLVED_CONTINUUM_INCREASE' if F(ratio[0])>1 else 'RESOLVED_CONTINUUM_DECREASE' if F(ratio[1])<1 else 'NUMERICALLY_UNRESOLVED'
    return ratio,status
def build(digest):
    from upstream import parameters
    card,p,section,pairs,digests=checked(digest);cases=[]
    for source in pairs:
        key=tuple(source[k] for k in KEYS);row=dict(zip(KEYS,key))
        try:
            par=parameters(card,section,*key);models={mode:prove_model(par,key[2],mode,source[mode],p) for mode in ['reference','feedback']};ratio,status=pairing(par,models)
            row.update(models=models,continuum_frequency_ratio_interval=ratio,paired_resolution=status,source_static_screen=source['source_static_screen'])
        except Exception as exc:row['retained_failure']=type(exc).__name__+':'+str(exc)
        cases.append(row);print(*key,'captured' if 'models' in row else row['retained_failure'],file=sys.stderr,flush=True)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),parent_digests=digests,cases=cases,two_field_continuum_model=True,source_physics_changed=False,full_rotor_model=False,empirical_validation=False,formal_proof_checker=False,physical_operating_points_admitted=False,material_parameters_identified=False,control_authority='none',proof_limits=p['limits'])
def audit(digest,study_sha):
    import audit as checker
    card,p,section,pairs,digests=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()) or report['parent_digests']!=digests:raise ValueError('report source binding differs')
    out=checker.check(report,card,section,p,pairs,True);checked(digest);return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)
def main():
    args=argparse.ArgumentParser();args.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for k in ['freeze','study','audit']:args.add_argument('--'+k+'-sha256')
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

