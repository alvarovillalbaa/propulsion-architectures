"""Exact cubic feasibility oracle and minimum uniform power discrepancy."""
from fractions import Fraction as Q
from math import isqrt
import momentum_records as record

old=record.module('_momentum_old_arithmetic',record.OWNER/'successors/advancing-propeller-v1/model.py')
SCALE=2**128
PI=old.pi_box()
K=(Q((2/PI[1]*SCALE).__floor__(),SCALE),Q((2/PI[0]*SCALE).__ceil__(),SCALE))

def mul(a,b):
    z=[x*y for x in a for y in b];return min(z),max(z)

def interval(c,l,h):
    lo=hi=Q(0)
    for v in reversed(c):
        lo,hi=mul((lo,hi),(l,h));lo+=v;hi+=v
    return lo,hi

def value(c,x):
    out=Q(0)
    for a in reversed(c):out=out*x+a
    return out

def product(a,b):
    c=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return c

def polynomial(t,p,k,delta=Q(0)):
    # Ascending coefficients; affine input order is slope,intercept.
    a,b=t;c,d=p;T=[b,a];P=[d+delta,c]
    pp=product(P,P);jtp=[Q(0)]+product(T,P);ttt=product(product(T,T),T)
    return [(pp[i] if i<len(pp) else 0)-jtp[i]-k*ttt[i] for i in range(4)]

def critical(c,l,h):
    a,b,d=3*c[3],2*c[2],c[1]
    if a==0:
        if b:
            x=-d/b
            if l<x<h:yield x,x
        return
    disc=b*b-4*a*d
    if disc<0:return
    n=isqrt(disc.numerator*SCALE*SCALE//disc.denominator);r=Q(n,SCALE)
    s=r if r*r==disc else r+Q(1,SCALE)
    roots=[]
    for sign in [-1,1]:
        ends=sorted([(-b+sign*r)/(2*a),(-b+sign*s)/(2*a)])
        u,v=max(l,ends[0]),min(h,ends[1])
        if u<=v and v>l and u<h and (u,v) not in roots:roots.append((u,v))
    yield from sorted(roots)

def at(pieces,x,shift):
    seg=next(s for s in pieces if Q(s[0])<=x<=Q(s[1]))
    return Q(seg[2]),Q(seg[3])+shift

def cells(pool,epsilon,Tname,Pname):
    shifts={'T_lo':-epsilon,'T_hi':epsilon,'P_lo':-epsilon,'P_hi':epsilon}
    sets=[pool[n] for n in [Tname,Pname,'P_hi']]
    edges=sorted({Q(x) for pieces in sets for s in pieces for x in s[:2]})
    result=[]
    for l,h in zip(edges,edges[1:]):
        T=at(pool[Tname],(l+h)/2,shifts[Tname]);P=at(pool[Pname],(l+h)/2,shifts[Pname]);U=at(pool['P_hi'],(l+h)/2,epsilon)
        cut=-T[1]/T[0] if T[0] else None
        points=[l,cut,h] if cut is not None and l<cut<h else [l,h]
        for a,b in zip(points,points[1:]):
            clipped=T if T[0]*(a+b)/2+T[1]>0 else (Q(0),Q(0))
            result.append((a,b,clipped,P,U))
    return result

def oracle(parts,delta):
    for idx,(l,h,T,P,U) in enumerate(parts):
        c,d=P;power=lambda x:c*x+d+delta
        for x in [l,h]:
            if power(x)<0:return False,{'cell':idx,'J':x,'reason':'NEGATIVE_POWER'}
        if T==(0,0):continue
        lower=polynomial(T,P,K[1],delta);upper=polynomial(T,P,K[0],delta)
        probes=[(l,l),(h,h),*critical(lower,l,h)]
        for a,b in probes:
            x=(a+b)/2
            if value(upper,x)<0:return False,{'cell':idx,'J':x,'reason':'IDEAL_POWER_DEFICIT'}
            if interval(lower,a,b)[0]<0:raise ArithmeticError('unresolved cubic sign')
    return True,None

def solve(parts,tolerance):
    slack=min((U[0]-P[0])*x+U[1]-P[1] for l,h,T,P,U in parts for x in [l,h])
    assert slack>=0
    okay,witness=oracle(parts,Q(0))
    base='PASS' if okay else 'VIOLATION'
    if okay:lo=hi=Q(0);steps=0
    else:
        lo=Q(0);hi=Q(1);steps=0
        while not oracle(parts,hi)[0]:
            hi*=2
            if hi>2**20:raise ArithmeticError('shift cap')
        while hi-lo>tolerance:
            mid=(lo+hi)/2;ok,w=oracle(parts,mid);steps+=1
            if ok:hi=mid
            else:lo=mid;witness=w
        assert oracle(parts,hi)[0]
    repair='ADMITTED_CONSTANT_REPAIR' if hi<=slack else 'NO_CONSTANT_REPAIR_WITHIN_SOURCE_BOUNDS' if lo>slack else 'NUMERICAL_BOUNDARY_UNRESOLVED'
    return {'base_gate':base,'delta_lower':lo,'delta_upper':hi,'source_upper_slack':slack,'repair':repair,
        'lower_witness':witness,'upper_certificate':{'support':[parts[0][0],parts[-1][1]],'complete_cells':len(parts),'P_nonnegative_and_cubic_nonnegative':True},'bisections':steps}
