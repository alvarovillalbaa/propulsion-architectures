"""Exact service capacity and complete positive-service efficiency witnesses."""
from fractions import Fraction as Q
import service_records as record

record.module('anchor_records',record.ANCHOR/'anchor_records.py')
anchor=record.module('_service_anchor',record.ANCHOR/'anchor_model.py')
sign=record.module('_service_closed_sign',record.PARENT/'unit_sign.py')

def check(parts,shape,L,x,t,p):
    curve=anchor.curves(parts,shape,L,x,t,p)
    if p<=0:return False,{'reason':'NONPOSITIVE_ANCHOR_POWER','J':x,'cell':None},curve
    clipped=[(a,b,T if T[0]*(a+b)/2+T[1]>0 else (Q(0),Q(0)),P,U) for a,b,T,P,U in curve]
    try:good,dual=anchor.gate.oracle(clipped,Q(0))
    except ArithmeticError:
        for a,b,T,P,U in clipped:
            assert min(P[0]*y+P[1] for y in [a,b])>=0
            if not sign.nonnegative(anchor.gate.polynomial(T,P,anchor.gate.K[1]),a,b):raise
        good,dual=True,None
    return good,dual,curve

def maximum(parts):
    candidates=[]
    for a,b,tl,(m,c),pl,ph in parts:
        xs=[a,b]
        if m<0:
            x=-c/(2*m)
            if a<x<b:xs.append(x)
        candidates.extend((m*x*x+c*x,x) for x in xs)
    return max(candidates,key=lambda pair:(pair[0],-pair[1]))

def capacity(parts,shape,L):
    value,x=maximum(parts);assert parts[0][0]>0 and value>0
    tl,t,pl,p=anchor.point(parts,x);okay,_,curve=check(parts,shape,L,x,t,p);assert okay and x*t==value
    return {'maximum_service':value,'J':x,'CT':t,'CP':p,'complete_cells':len(curve)}

def universal(sigma,Jmax):
    assert sigma>0 and Jmax>0
    k0,k1=anchor.gate.K
    lo=anchor.gate.old.root(1+4*k0*sigma/Jmax**3,128)[0]
    hi=anchor.gate.old.root(1+4*k1*sigma/Jmax**3,128)[1]
    lower,upper=2/(1+hi),2/(1+lo);assert 0<lower<=upper<1
    return {'Jmax':Jmax,'radical_lower':lo,'radical_upper':hi,'lower':lower,'upper':upper}

def solve(parts,shape,L,x,sigma,tolerance):
    tl,th,pl,ph=anchor.point(parts,x);t=max(tl,sigma/x);assert 0<t<=th
    lower=max(Q(0),pl);upper=ph;okay,dual,_=check(parts,shape,L,x,t,lower);steps=0
    if okay:upper=lower;dual=None
    else:
        assert check(parts,shape,L,x,t,upper)[0]
        while upper-lower>tolerance:
            middle=(lower+upper)/2;good,w,_=check(parts,shape,L,x,t,middle);steps+=1
            if good:upper=middle
            else:lower=middle;dual=w
    okay,_,curve=check(parts,shape,L,x,t,upper);assert okay
    minimum=min(P[0]*y+P[1] for a,b,T,P,U in curve for y in [a,b]);assert minimum>0
    return {'J':x,'CT':t,'service':x*t,'minimum_p_lower':lower,'minimum_p_upper':upper,'lower_dual':dual,
        'bisections':steps,'complete_cells':len(curve),'global_power_min':minimum,'efficiency_witness':x*t/upper}
