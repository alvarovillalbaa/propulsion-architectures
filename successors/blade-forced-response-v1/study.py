"""Source-bound first capture/audit, with read-only exact byte replay."""
import argparse
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-forced-response/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','response.py','reference.py','audit.py','study.py','tests/unit/test_response.py','development.json')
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
    if len(raw)>4194304:raise ValueError('bounded report exceeded; first claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,binding in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined upstream path')
        path=(OWNER/p).resolve()
        if not path.is_relative_to(OWNER):raise ValueError('source escape')
        raw=path.read_bytes()
        if sha(raw)!=binding['sha256'] or len(raw)!=binding['bytes']:raise ValueError('source drift: '+rel)
    critical=load((OWNER/'successors/blade-critical-speeds-v1/results/study.json').read_bytes())
    modal=load((OWNER/'successors/blade-modes-v1/results/independent.json').read_bytes())
    if modal['status']!='PASS' or modal['empirical_validation'] is not False:raise ValueError('modal parent admission differs')
    roots={str(c['harmonic']):c['roots'][0]['rpm'] for c in critical['cases'] if c['elements']==64 and c['roots']}
    zero=next(v for v in modal['references'] if v['rpm']=='0')
    lambda0=next(v for v in zero['orders'] if v['order']==24)['modes'][0]['lambda']
    return load((OWNER/'successors/centrifugal-stiffening-v1/card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),roots,lambda0
def cases(protocol,roots):
    import response as r
    with localcontext(r.context()):
        return [{'harmonic':h,'speed_ratio':ratio,'rpm':r.token(D(roots[str(h)])*D(ratio)),'zeta_ref':z,'load_shape':shape}
                for h in protocol['harmonics'] for ratio in protocol['speed_ratios'] for z in protocol['zeta_ref'] for shape in protocol['load_shapes']]
def checked(freeze_sha):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=freeze_sha:raise ValueError('external freeze digest differs')
    freeze=load(raw)
    if freeze['version']!=VERSION or set(freeze['files'])!=set(FILES):raise ValueError('local freeze closure differs')
    for rel,h in freeze['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen local source drift: '+rel)
    return sources()
def build(freeze_sha):
    import response as r
    card,protocol,roots,lambda0=checked(freeze_sha);rows=[]
    for case in cases(protocol,roots):
        try:
            meshes={}
            for n in protocol['elements']:
                out,p,pieces=r.fe(card,case['rpm'],case['harmonic'],case['zeta_ref'],lambda0,case['load_shape'],n)
                meshes[str(n)]=out
                if n==64:
                    with localcontext(r.context()):regime=r.regimes(card,p,pieces)
            rows.append({'case':case,'meshes':meshes,'regime_by_force':regime})
        except Exception as e:rows.append({'case':case,'retained_failure':type(e).__name__+': '+str(e)})
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'canonical_root_RPM':roots,'canonical_zero_spin_lambda':lambda0,'cases':rows,'unit_force_cases':60,'scheduled_FE_solves':180,
            'force_N_alternatives':['1','50'],'amplitude_scale_rule':'u and response probes scale by F; cycle-average energy and power scale by F^2.50N is derived from1N, not an independent solve.',
            'empirical_validation':False,'qualified_strength_or_rotor_safety':False,'control_authority':'none',
            'units':{'rpm':'RPM','u':'w/span, dimensionless complex phasor at1N','energy':'J at1N','power':'W at1N','zeta_ref':'authored zero-spin first-mode viscous ratio'},
            'limits':['Unloaded straight uniform infinitesimal Euler-Bernoulli flap model with authored mass damping and zero-mean harmonic force.','Formal responses outside authored linear-regime criteria retained; no nonlinear physical amplitude or strength claim.','Bounds enclose serialized finite fields only; no certified continuum-response error or empirical calibration.','No torsion,lag,precone,shear,rotary inertia,aerodynamic coupling,fatigue or assembly qualification.']}
def audit(freeze_sha,study_sha):
    import audit as a
    card,protocol,roots,lambda0=checked(freeze_sha);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=freeze_sha or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    result=a.check(report,card,protocol,cases(protocol,roots),lambda0);checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**result}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for name in ('freeze','study','audit'):parser.add_argument('--'+name+'-sha256')
    args=parser.parse_args();action=args.action
    if action=='seal':
        if (HERE/'results').exists():raise ValueError('first attempt/outcome exists; cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif action in ('capture','audit'):
        checked(args.freeze_sha256)
        exclusive(HERE/('results/first-attempt.json' if action=='capture' else 'results/first-audit-attempt.json'),{'action':action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
        value=build(args.freeze_sha256) if action=='capture' else audit(args.freeze_sha256,args.study_sha256)
        print(exclusive(HERE/('results/study.json' if action=='capture' else 'results/independent.json'),value))
        return int(action=='audit' and value['status']!='PASS')
    else:
        path=HERE/('results/study.json' if action=='replay' else 'results/independent.json');raw=path.read_bytes()
        expected=args.study_sha256 if action=='replay' else args.audit_sha256
        if sha(raw)!=expected:raise ValueError('first output digest differs')
        actual=build(args.freeze_sha256) if action=='replay' else audit(args.freeze_sha256,args.study_sha256)
        if raw!=encoded(actual):raise ValueError('first output bytes differ')
        print('PASS exact '+action+' bytes '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
