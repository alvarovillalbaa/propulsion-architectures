"""Source-bound first attempts and read-only replay of two-field shear study."""
import argparse
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-shear/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','engine.py','independent.py','audit.py','study.py','tests/unit/test_shear.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.50E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def load(raw):
    def unique(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    def refuse(_):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)
def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('bounded report exceeded;first attempt retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,b in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined upstream path')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('upstream path escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream source drift:'+rel)
    prior=load((OWNER/'successors/blade-forced-response-v1/results/study.json').read_bytes())
    rayleigh=load((OWNER/'successors/blade-rayleigh-v1.0.1/results/independent.json').read_bytes())
    if rayleigh['status']!='PASS':raise ValueError('Rayleigh baseline not admitted')
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),prior
def rayleigh_response(case):
    report=load((OWNER/'successors/blade-rayleigh-v1.0.1/results/study.json').read_bytes())
    wanted={k:v for k,v in case.items() if k!='nu'}
    return next(v['meshes']['64'] for v in report['responses'] if v['case']==dict(wanted,variant='full_rayleigh'))
def cases(protocol,prior):
    original=[row['case'] for row in prior['cases']]
    return [dict(c,nu=protocol['central_poisson_ratio']) for c in original]+[dict(c,nu=nu) for nu in protocol['poisson_ratios'] if nu!=protocol['central_poisson_ratio'] for c in original if c['speed_ratio']=='1']
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('local source closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen local source drift:'+rel)
    return sources()
def build(digest):
    import engine as e
    card,protocol,prior=checked(digest);roots=[];responses=[]
    for nu in protocol['poisson_ratios']:
        for h in protocol['harmonics']:
            for n in protocol['root_elements']:
                try:roots.append(e.fe_roots(card,nu,protocol['shear_factor'],n,h,protocol['max_rpm']))
                except Exception as exc:roots.append({'nu':nu,'harmonic':h,'elements':n,'retained_failure':type(exc).__name__+': '+str(exc)})
    for case in cases(protocol,prior):
        try:responses.append({'case':case,'meshes':{str(n):e.fe_response(card,case,prior['canonical_zero_spin_lambda'],n,protocol['shear_factor']) for n in protocol['response_elements']}})
        except Exception as exc:responses.append({'case':case,'retained_failure':type(exc).__name__+': '+str(exc)})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'roots':roots,'responses':responses,
            'counts':{'FE_crossing_cases':27,'unit_force_conditions':84,'FE_forced_solves':252,'derived_force_alternatives':168},'poisson_ratio_evidence':'authored_sensitivity','shear_factor':protocol['shear_factor'],
            'model':'Independent u=w/L and section rotation psi;clamp u=psi=0,root u_s free. K0=integral psi_s^2+sigma*(u_s-psi)^2,spin=kappa*(integral q*u_s^2-tau*psi^2),mass=integral u^2+tau*psi^2. Parent alpha fixed;C=alpha*M_total.',
            'units':{'rpm':'RPM','u':'dimensionless displacement phasor at1N','psi':'rad phasor at1N','energy':'cycle-average J at1N','power':'cycle-average W at1N'},
            'empirical_validation':False,'qualified_strength_or_rotor_safety':False,'control_authority':'none','continuum_count_theorem_transferred':False,
            'limits':['Poisson ratios and5/6 shear factor are authored sensitivities,not material identification.','Compatible polynomial trial spaces include a nontrivial zero-shear Rayleigh subspace;no reduced quadrature or dropped shear energy.','Full model remains infinitesimal,uniform,unloaded transverse base and uncoupled flap;no physical calibration,warping,lag,torsion,precone,aeroelasticity,transients or nonlinear saturation.','Five authored approximation criteria include section rotation and mean shear;neither qualifies material strength or operation.','Fine-field enclosures do not certify continuum-response errors or physical uncertainty.']}
def audit(digest,study_sha):
    import audit as a
    card,protocol,prior=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,card,protocol,prior);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for name in ('freeze','study','audit'):p.add_argument('--'+name+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first attempt/outcome exists;cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action in ('capture','audit'):
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output digest differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('first output bytes differ')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
