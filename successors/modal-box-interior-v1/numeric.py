"""Directed interval critical ratio; old generic arithmetic only is shared."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'spinning-torsion-v1/intervals.py'
sp=importlib.util.spec_from_file_location('_box_interior_directed',path);a=importlib.util.module_from_spec(sp);sp.loader.exec_module(a)
I=a.I;PI=a.pi_bounds();ALPHA=PI.square()/4


def trig(x,cosine=False):
    x=I(x);center=(Q(x.lo)+Q(x.hi))/2;n=round(center/((Q(PI.lo)+Q(PI.hi))/2));value=a.trig_box(x-n*PI,cosine)
    return -value if n%2 else value


def critical_residual(b):
    B=I(b);k=((I(1)+4*B.square()).sqrt()-1)/2
    return B*trig(B)/trig(B,True)-k


def critical(p):
    lo,hi=Q(PI.hi),5*Q(PI.lo)/4;steps=0
    assert critical_residual(lo).hi<0 and critical_residual(hi).lo>0
    for _ in range(p['maximum_bisections']):
        if hi-lo<=Q(p['root_width_exact']):break
        mid=(lo+hi)/2;value=critical_residual(mid)
        if value.hi<0:lo=mid
        elif value.lo>0:hi=mid
        else:break
        steps+=1
    assert critical_residual(lo).hi<0 and critical_residual(hi).lo>0
    B=I(lo,hi);K=((I(1)+4*B.square()).sqrt()-1)/2;a0,b0=Q(0),Q(PI.lo)/2-Q(p['pole_margin_exact']);first_steps=0
    def f(x):return I(x)*trig(x)/trig(x,True)-K
    assert f(a0).hi<0 and f(b0).lo>0
    for _ in range(p['maximum_bisections']):
        if b0-a0<=Q(p['root_width_exact']):break
        mid=(a0+b0)/2;value=f(mid)
        if value.hi<0:a0=mid
        elif value.lo>0:b0=mid
        else:break
        first_steps+=1
    assert f(a0).hi<0 and f(b0).lo>0
    first=I(a0,b0).square();second=B.square();h=K*(K+1)-second
    assert h.lo<=0<=h.hi and K.lo>1 and K.hi<10
    return {'beta2_interval':[str(lo),str(hi)],'kappa_interval':K.dump(),'beta1_interval':[str(a0),str(b0)],
        'lambda1_interval':first.dump(),'lambda2_interval':second.dump(),'S_interval':((I(1)+I(1)/K)*first).dump(),
        'T_interval':((I(1)+I(1)/K)*second).dump(),'ratio_interval':(second/first).dump(),'stationarity_residual':h.dump(),
        'critical_bisections':steps,'first_mode_bisections':first_steps,'definitions_are_correlated':True}
