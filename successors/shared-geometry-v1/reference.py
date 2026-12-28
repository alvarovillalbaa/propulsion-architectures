"""Exact polynomial readback, positive Prandtl bounds and fresh geometry controls."""
from decimal import Decimal as D,localcontext,ROUND_FLOOR,ROUND_CEILING
from fractions import Fraction as F
import copy
import importlib.util
from pathlib import Path
import sys
import geometry as g

parent=Path(__file__).resolve().parent.parent/'blade-identifiability-v1'
sys.path.insert(0,str(parent))
spec=importlib.util.spec_from_file_location('geometry_exposed_polynomial',parent/'reference.py')
beam=importlib.util.module_from_spec(spec);spec.loader.exec_module(beam)


def quadratic(A,x):return sum((x[i]*A[i][j]*x[j] for i in range(len(x)) for j in range(len(x))),F(0))


def polynomial_geometry(card,nu,kappa_s,source):
    eta,_,_=beam.old.physical(card,'3000');tau,sigma=g.e.parameters(card,nu,kappa_s)
    order,h=source['order'],source['harmonic'];B,Q,M,G=beam.forms(eta,tau,order)
    _,_,M0,_=beam.forms(eta,F(0),order);_,_,_,Gplus=beam.forms(eta+1,tau,order)
    n=len(B);x=list(map(F,source['vector']))
    K=[[B[i][j]+sigma*Q[i][j] for j in range(n)] for i in range(n)]
    H=[[h*h*M[i][j]-G[i][j] for j in range(n)] for i in range(n)]
    R=[[(M[i][j]-M0[i][j])/tau for j in range(n)] for i in range(n)]
    Teta=[[Gplus[i][j]-G[i][j] for j in range(n)] for i in range(n)]
    den=quadratic(H,x);s=sigma*quadratic(Q,x)/(2*quadratic(K,x))
    u=-tau*(h*h+1)*quadratic(R,x)/(2*den);v=eta*quadratic(Teta,x)/(2*den)
    # Keep exact quotient arithmetic for the independent scalar checks, but bound report size.
    with localcontext(g.torsion.context()):s,u,v=(F(g.dec(q)) for q in (s,u,v))
    return dict(nu=nu,harmonic=h,order=order,s_exact=str(s),u_exact=str(u),v_exact=str(v),
                geometry_row_exact=list(map(str,g.flap_row(s,u,v))),
                reconstruction='Exact rational polynomial integrals of exposed parent vector;no new baseline spectrum')


def prandtl_shape(card,order):
    if type(order) is not int or not 2<=order<=128:raise ValueError('bounded Prandtl order required')
    c,t,_,_=g.torsion.geometry(card);r2=(c/t)**2
    sums=[]
    for rounding in (ROUND_FLOOR,ROUND_CEILING):
        with localcontext(g.torsion.context(rounding)):
            S=D(0);U=D(0)
            for m in range(1,2*order,2):
                for n in range(1,2*order,2):
                    den=F(m*m)+n*n*r2;term=1/(m*m*n*n*den)
                    S+=g.dec(term);U+=g.dec(term*n*n*r2/den)
            sums.append((F(S),F(U)))
    n0=2*order+1;tail=2*(F(1,n0**4)+F(1,6*n0**3))*(1+1/r2);a=t*t/(c*c+t*t)
    lo=sums[0][1]/(sums[1][0]+tail)-a;hi=(sums[1][1]+tail)/sums[0][0]-a
    return dict(order=order,thickness_log_derivative_lower_exact=str(lo),thickness_log_derivative_upper_exact=str(hi),
                scope='Positive Prandtl-series derivative enclosure within the stated section model')


def inverse(A):
    n=len(A);M=[[F(v) for v in row]+[F(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        pivot=next(i for i in range(j,n) if M[i][j]);M[j],M[pivot]=M[pivot],M[j]
        v=M[j][j];M[j]=[x/v for x in M[j]]
        for i in range(n):
            if i!=j:
                v=M[i][j];M[i]=[x-v*y for x,y in zip(M[i],M[j])]
    return [r[n:] for r in M]


def finite_controls(card,protocol,baseline):
    out=[]
    with localcontext(beam.old.context()):
        for h in protocol['harmonics']:
            ref=next(r for r in baseline if r['nu']=='1/3' and r['order']==12 and r['harmonic']==h)
            for j,key in enumerate(g.DIMENSIONS):
                rows=[]
                for step in protocol['finite_difference_log_steps']:
                    rpms=[]
                    for sign in (-1,1):
                        changed=copy.deepcopy(card);changed['geometry'][key]=str(D(card['geometry'][key])*(sign*D(step)).exp())
                        result=beam.spectrum(changed,'1/3',protocol['shear_factor'],12,h)
                        rpms.append(result['rpm'])
                    rows.append(dict(step=step,minus_rpm=rpms[0],plus_rpm=rpms[1],derivative=(rpms[1].ln()-rpms[0].ln())/(2*D(step))))
                rich=(4*rows[1]['derivative']-rows[0]['derivative'])/3
                out.append(dict(harmonic=h,dimension=key,steps=rows,Richardson_derivative=rich,
                                baseline_derivative_exact=ref['geometry_row_exact'][j],new_spectra=4))
    return out
