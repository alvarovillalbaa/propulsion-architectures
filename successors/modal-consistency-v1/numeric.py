"""Pinned directed Decimal60 arithmetic; new boundary certificates only."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
path=Path(__file__).resolve().parents[1]/'spinning-torsion-v1/intervals.py'
sp=importlib.util.spec_from_file_location('_modal_consistency_directed',path);a=importlib.util.module_from_spec(sp);sp.loader.exec_module(a)
I=a.I;PI=a.pi_bounds();ALPHA=PI.square()/4


def trig(value,cosine=False):
    value=I(value);center=(Q(value.lo)+Q(value.hi))/2;n=round(center/((Q(PI.lo)+Q(PI.hi))/2))
    result=a.trig_box(value-n*PI,cosine);return -result if n%2 else result


def sigma(b):
    if Q(b)==0:return I(1)
    x=I(b);return x.square()+x*trig(x,True)/trig(x)


def inverse_sigma(lo,hi,p):
    lo,hi=Q(lo),Q(hi);assert 1<lo<=hi<Q(ALPHA.lo)
    a0=Q(0);b0=Q(PI.lo)/2-Q(p['pole_margin_exact']);target=I(lo,hi)
    assert sigma(b0).lo>target.hi
    steps=0
    for _ in range(p['maximum_bisections']):
        if b0-a0<=Q(p['root_width_exact']):break
        mid=(a0+b0)/2;value=sigma(mid)-target
        if value.hi<0:a0=mid
        elif value.lo>0:b0=mid
        else:break
        steps+=1
    assert sigma(a0).hi<lo and sigma(b0).lo>hi
    return a0,b0,steps


def second_massless(klo,khi,p):
    klo,khi=Q(klo),Q(khi);assert 0<klo<=khi
    low=Q(PI.hi);high=3*Q(PI.lo)/2-Q(p['pole_margin_exact']);K=I(klo,khi)
    def f(b):return I(b)*trig(b)/trig(b,True)-K
    assert f(low).hi<0 and f(high).lo>0;steps=0
    for _ in range(p['maximum_bisections']):
        if high-low<=Q(p['root_width_exact']):break
        mid=(low+high)/2;value=f(mid)
        if value.hi<0:low=mid
        elif value.lo>0:high=mid
        else:break
        steps+=1
    assert f(low).hi<0 and f(high).lo>0
    return low,high,steps


def boundary(S,p):
    lo,hi=Q(S.lo),Q(S.hi);assert hi>1 and hi<Q(ALPHA.lo)
    crossing=lo<=1
    b0,b1,steps=inverse_sigma(hi,hi,p) if crossing else inverse_sigma(lo,hi,p)
    def stiffness(b):return I(b)*trig(b)/trig(b,True)
    K=I(0,stiffness(b1).hi) if crossing else I(stiffness(b0).lo,stiffness(b1).hi)
    if crossing:
        c0,c1,more=second_massless(Q(K.hi),Q(K.hi),p);lower=(I(1)+I(1)/I(K.hi))*PI.square()
        value=[str(lower.lo),None];beta2=[str(Q(PI.lo)),str(c1)]
    else:
        c0,c1,more=second_massless(Q(K.lo),Q(K.hi),p);value=((I(1)+I(1)/K)*I(c0,c1).square()).dump();beta2=[str(c0),str(c1)]
    return {'S_interval':S.dump(),'crosses_S_one':crossing,'massless_first_beta_interval':[str(Q(0) if crossing else b0),str(b1)],
        'massless_kappa_interval':K.dump(),'massless_second_beta_interval':beta2,'massless_T_interval':value,'bisections':steps+more}
