"""Exact rational guards for the separately documented continuum count proof."""
from fractions import Fraction as F
from math import isqrt
import argparse,hashlib,json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae03/blade-count-theorem/1.0.0'
FILES=('README.md','protocol.json','source-contract.json','prove.py','tests/unit/test_bound.py')


def atan_bounds(x,n):
    if not 0<=x<1 or type(n) is not int or not 1<=n<=32:raise ValueError('bounded alternating arctan input required')
    s=sum(((-1)**k*x**(2*k+1)/(2*k+1) for k in range(n)),F(0))
    t=s+(-1)**n*x**(2*n+1)/(2*n+1)
    return min(s,t),max(s,t)


def pi_bounds():
    a,b=atan_bounds(F(1,5),4);c,d=atan_bounds(F(1,239),2)
    return 16*a-4*d,16*b-4*c


def sqrt_bounds(x,digits=6):
    if x<0 or type(digits) is not int or not 0<=digits<=12:raise ValueError('bounded nonnegative square root required')
    scale=10**digits;k=isqrt((x.numerator*scale*scale)//x.denominator)
    lo=F(k,scale);return lo,lo if lo*lo==x else F(k+1,scale)


def guards(eta,cap):
    a,b=pi_bounds();delta_lo,delta_hi=F(11,100),F(4,35)
    cosh_sine_lower=(1+F(23,5)**2/2)*(delta_lo-delta_hi**3/6)
    G=eta/3+F(4,15);higher_margin=F(23,5)**4-8*cap
    results={'nonnegative_eta':eta>=0,'positive_cap':cap>0,'pi_lower':a>F(157,50),'pi_upper':b<F(22,7),
             'second_beta_sign':cosh_sine_lower>1,'higher_modes_excluded':higher_margin>0}
    bounds=[]
    for h in (2,3):
        B=F(h*h,5)-G;form=4-cap*B
        results[str(h)+'P_trial_negative']=form<0
        results[str(h)+'P_positive_trial_B']=B>0
        bounds.append({'harmonic':h,'trial_dynamic_form_at_cap':form,'kappa_lower':F(12,h*h-1),
                       'kappa_upper':4/B if B>0 else None})
    return results,{'pi_enclosure':[a,b],'cosh_sine_lower':cosh_sine_lower,'higher_mode_margin':higher_margin,
                    'trial_G':G,'root_bounds':bounds}


def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):
    def convert(x):
        if isinstance(x,F):return str(x)
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(tuple,list)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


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
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=encoded(obj)
    if len(raw)>262144:raise ValueError('proof artifact budget exceeded')
    with path.open('xb') as stream:stream.write(raw)
    return sha(raw)


def sources():
    c=load((HERE/'source-contract.json').read_bytes())
    for rel,r in c['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        target=(OWNER/p).resolve()
        if not target.is_relative_to(OWNER):raise ValueError('source escape')
        raw=target.read_bytes()
        if sha(raw)!=r['sha256'] or len(raw)!=r['bytes']:raise ValueError('source drift: '+rel)
    return c


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('proof freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('proof source closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen proof drift')
    return sources()


def build(digest):
    c=checked(digest);card=load((OWNER/c['card']).read_bytes());g,m=card['geometry'],card['material']
    pi=F(load((OWNER/c['pi_protocol']).read_bytes())['pi_decimal'])
    L,t,r0,E,rho=(F(x) for x in (g['span_m'],g['thickness_m'],g['root_radius_m'],m['youngs_modulus_Pa'],m['density_kg_m3']))
    chord=F(g['chord_m'])
    speed=F(3000);omega=speed*2*pi/60;scale2=E*t*t/(12*rho*L**4)
    cap=omega*omega/scale2;eta=r0/L
    checks,proof=guards(eta,cap);checks['positive_uniform_parameters']=all(x>0 for x in (L,t,chord,E,rho)) and r0>=0
    passed=all(checks.values())
    if passed:
        for root in proof['root_bounds']:
            root['rpm_lower_enclosure']=sqrt_bounds(root['kappa_lower']*scale2*(60/(2*pi))**2)
            root['rpm_upper_enclosure']=sqrt_bounds(root['kappa_upper']*scale2*(60/(2*pi))**2)
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'status':'PASS_EXACT_MODEL_COUNT' if passed else 'INDETERMINATE',
            'timing':'Separate analytic followup after numerical count exposure, not independent empirical confirmation.',
            'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'eta':eta,'kappa_cap':cap,
            'guards':checks,'proof_values':proof,'continuum_model_counts':{'1P':0,'2P':1,'3P':1} if passed else None,
            'certificate_scope':'Only the uniform unloaded Euler-Bernoulli centrifugal-flap model and exact recorded parameter conventions under the README derivation.',
            'physical_validation':False,'control_authority':'none','precise_continuum_root_localization_certified':False}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','replay'));p.add_argument('--freeze-sha256');p.add_argument('--report-sha256');a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('proof outcome/claim already exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action=='capture':
        checked(a.freeze_sha256);exclusive(HERE/'results/first-attempt.json',{'freeze_sha256':a.freeze_sha256})
        result=build(a.freeze_sha256);print(exclusive(HERE/'results/count-proof.json',result));return 0 if result['status']=='PASS_EXACT_MODEL_COUNT' else 1
    else:
        raw=(HERE/'results/count-proof.json').read_bytes()
        if sha(raw)!=a.report_sha256 or raw!=encoded(build(a.freeze_sha256)):raise ValueError('first proof bytes differ')
        print('PASS exact proof bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
