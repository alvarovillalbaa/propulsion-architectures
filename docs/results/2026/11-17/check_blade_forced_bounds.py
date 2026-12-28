"""Postcapture exact-rational certificate over saved FE and Ritz vectors.

The frozen bound routine quantizes polynomial coefficients to50 digits before
forming controls. This additional check proves the published bounds enclose
the exact polynomial expansions of the saved vectors themselves, closing that
rounding boundary for these recorded cases without changing first results.
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[4]
STAGE=OWNER/'successors/blade-forced-response-v1'
sys.path.insert(0,str(STAGE))
import study
import response

def add(a,b):return (a[0]+b[0],a[1]+b[1])
def scale(a,c):return (a[0]*c,a[1]*c)
def extrema(pieces):
    upper=[F(0)]*3;lower=[F(0)]*3
    for h,a in pieces:
        for rank in range(3):
            degree=len(a)-1
            controls=[tuple(sum((a[j][c]*F(comb(k,j),comb(degree,j)) for j in range(k+1)),F(0)) for c in (0,1)) for k in range(degree+1)]
            upper[rank]=max(upper[rank],*(x*x+y*y for x,y in controls))
            for t in (F(0),F(1,4),F(1,2),F(3,4),F(1)):
                x,y=(sum((v[c]*t**j for j,v in enumerate(a)),F(0)) for c in (0,1))
                lower[rank]=max(lower[rank],x*x+y*y)
            a=[scale(v,F(j)/h) for j,v in enumerate(a) if j] or [(F(0),F(0))]
    return lower,upper

def main():
    card,_,_,_=study.checked('9a7c8b49cfa59606d454d7b10dd3c47075a02e9fffb20854c47a4ca070624309')
    primary=study.load((STAGE/'results/study.json').read_bytes());independent=study.load((STAGE/'results/independent.json').read_bytes())
    g,m=card['geometry'],card['material']; L,t,r0=(F(g[k]) for k in ('span_m','thickness_m','root_radius_m'))
    E,rho=F(m['youngs_modulus_Pa']),F(m['density_kg_m3']);eta=r0/L;pi=F(str(response.parent('modal.py').PI))
    spectral=response.parent('spectral.py');basis=spectral.exact_matrices(24,eta)[0]
    checks=0;failures=[];records=[]
    for row,ref in zip(primary['cases'],independent['references']):
        assert row['case']==ref['case'];h=F(1,64);v=[(F(0),F(0))]*2+[tuple(map(F,x)) for x in row['meshes']['64']['vector']]
        H=[[F(1),F(0),F(-3),F(2)],[F(0),h,-2*h,h],[F(0),F(0),F(3),F(-2)],[F(0),F(0),-h,h]]
        pieces=[(h,[tuple(sum((v[2*e+j][c]*H[j][k] for j in range(4)),F(0)) for c in (0,1)) for k in range(4)]) for e in range(64)]
        u=[tuple(map(F,x)) for x in ref['orders']['24']['coefficients']]
        polynomial=[tuple(sum((u[j][c]*basis[j][k] for j in range(24) if k<len(basis[j])),F(0)) for c in (0,1)) for k in range(26)]
        omega=F(row['case']['rpm'])*2*pi/60
        axial=rho*omega*omega*L*L*(eta+F(1,2))/E
        for kind,field,regimes in (('FE64',pieces,row['regime_by_force']),('polynomial24',[(F(1),polynomial)],ref['orders']['24']['regime_by_force'])):
            low,high=extrema(field)
            for rr in regimes:
                force=F(rr['force_N'])
                for rank,key in enumerate(('deflection_span_fraction','slope_rad','total_normal_strain')):
                    b=rr['bounds'][key];factor=force if rank<2 else force*t/(2*L)
                    lo=F(b['lower']);hi=F(b['upper'])-(axial if rank==2 else 0)
                    for label,condition in (('lower',lo>=0 and (lo/factor)**2<=low[rank]),('upper',hi>=0 and (hi/factor)**2>=high[rank])):
                        checks+=1
                        if not condition:failures.append({'case':row['case'],'basis':kind,'force_N':str(force),'metric':key,'bound':label})
            records.append({'case':row['case'],'basis':kind,'checks':12})
    result={'status':'PASS' if not failures else 'FAIL','exact_rational_predicates':checks,'failures':failures,'records':records,
            'scope':'Exact rational Bernstein-control upper and sampled lower inequalities for the polynomial expansion of saved FE64 vectors and polynomial24 Ritz coefficients, with exact source geometry and fixed decimal-pi centrifugal DC. No square-root rounding is needed in this check.',
            'rounding_boundary':'Frozen solver bounds were formed after50-digit polynomial coefficient quantization. This separately authored postcapture check verifies their enclosure of unrounded exact expansions of saved vectors for all120 recorded fields. It is not a universal guarantee for other inputs or a rewrite of the first capture.',
            'primary_sha256':study.sha((STAGE/'results/study.json').read_bytes()),'independent_sha256':study.sha((STAGE/'results/independent.json').read_bytes()),
            'continuum_response_error_certified':False,'empirical_validation':False,'control_authority':'none'}
    study.exclusive(Path(__file__).parent/'blade-forced-exact-field-bounds.json',result)
    print(result['status'],checks,'predicates',len(failures),'failures')
    if failures:raise SystemExit(1)

if __name__=='__main__':main()
