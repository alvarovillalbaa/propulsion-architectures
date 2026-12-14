"""Frozen rotating-Rayleigh first attempts and exact read-only replay."""
import argparse
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-rayleigh/1.0.1'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','engine.py','audit.py','study.py','tests/unit/test_rayleigh.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.50E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)):return [convert(v) for v in x]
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
    if len(raw)>4194304:raise ValueError('bounded report exceeded; first claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,b in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined upstream path')
        path=(OWNER/p).resolve()
        if not path.is_relative_to(OWNER):raise ValueError('upstream source escape')
        raw=path.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream source drift: '+rel)
    prior=load((OWNER/'successors/blade-forced-response-v1/results/study.json').read_bytes())
    parent_audit=load((OWNER/'successors/blade-forced-response-v1/results/independent.json').read_bytes())
    if parent_audit['status']!='PASS' or parent_audit['study_sha256']!=sha((OWNER/'successors/blade-forced-response-v1/results/study.json').read_bytes()):raise ValueError('parent response admission differs')
    card=load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes())
    roots=load((OWNER/'successors/blade-critical-speeds-v1/results/study.json').read_bytes())
    return card,load((HERE/'protocol.json').read_bytes()),prior,roots
def cases(protocol,prior):
    original=[x['case'] for x in prior['cases']]
    return [dict(c,variant='full_rayleigh') for c in original]+[dict(c,variant='rotary_mass_only') for c in original if c['speed_ratio']=='1']
def checked(freeze_sha):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=freeze_sha:raise ValueError('external freeze digest differs')
    freeze=load(raw)
    if freeze['version']!=VERSION or set(freeze['files'])!=set(FILES):raise ValueError('local frozen closure differs')
    for rel,h in freeze['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen local drift: '+rel)
    return sources()
def build(freeze_sha):
    import engine as e
    card,protocol,prior,oldroots=checked(freeze_sha);roots=[];responses=[]
    for variant in protocol['root_variants']:
        for h in protocol['harmonics']:
            for n in protocol['root_elements']:
                try:roots.append(e.fe_roots(card,h,n,variant,protocol['max_rpm']))
                except Exception as exc:roots.append({'variant':variant,'harmonic':h,'elements':n,'retained_failure':type(exc).__name__+': '+str(exc)})
    for case in cases(protocol,prior):
        try:responses.append({'case':case,'meshes':{str(n):e.forced_FE(card,case,prior['canonical_zero_spin_lambda'],n) for n in protocol['elements']}})
        except Exception as exc:responses.append({'case':case,'retained_failure':type(exc).__name__+': '+str(exc)})
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'roots':roots,'responses':responses,'tau_exact':str(e.tau(card)),
            'model':'Full Rayleigh: M_total=M+tau*S,K=Kb+kappa*(G-tau*S). Mass-only ablation: M_total=M+tau*S,K=Kb+kappa*G.',
            'counts':{'FE_crossing_cases':18,'unit_force_response_cases':72,'FE_forced_solves':216,'derived_force_alternatives':144},
            'units':{'rpm':'RPM','u':'dimensionless w/span phasor at1N','energy':'cycle-average J at1N','power':'cycle-average W at1N'},
            'comparison':'Inherited60 Euler-Bernoulli response conditions are exposed inputs. Full Rayleigh repeats all60; mass-only ablation repeats12 center conditions. Canonical alpha and physical speeds are fixed to parent for matched comparisons, not recalibrated per model.',
            'empirical_validation':False,'control_authority':'none','continuum_count_theorem_transferred':False,'qualified_strength_or_rotor_safety':False,
            'limits':['Sectional rotary kinetic and spin terms added; shear,warping,torsion,lag,precone,axial extension dynamics,aerodynamic feedback,transients and nonlinear saturation absent.','Force,damping and approximation limits remain authored; prior exposed cases are not independent empirical validation.','Mass-only variant is an intentionally incomplete rotating-section energy ablation.','Finite-field bounds do not certify continuum-response error or physical amplitude outside the approximation regime.']}
def audit(freeze_sha,study_sha):
    import audit as a
    card,protocol,prior,oldroots=checked(freeze_sha);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=freeze_sha or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,card,protocol,prior,oldroots);checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**out}
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for name in ('freeze','study','audit'):p.add_argument('--'+name+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first attempt/outcome exists; cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{rel:sha((HERE/rel).read_bytes()) for rel in FILES}}))
    elif a.action in ('capture','audit'):
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output digest differs')
        actual=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(actual):raise ValueError('first output bytes differ')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
