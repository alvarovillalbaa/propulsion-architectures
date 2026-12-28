"""Exact sign at cubic endpoints and rational/quadratic-surd critical points."""
from fractions import Fraction as Q

def sign(x):return (x>0)-(x<0)

def surd_sign(a,b,d):
    assert d>=0
    if b==0 or d==0:return sign(a)
    if a==0:return sign(b)
    if sign(a)==sign(b):return sign(a)
    comparison=a*a-b*b*d
    return 0 if comparison==0 else sign(a) if comparison>0 else sign(b)

def value(poly,x):
    result=Q(0)
    for coefficient in reversed(poly):result=result*x+coefficient
    return result

def nonnegative(poly,l,h):
    p=list(map(Q,poly));l,h=Q(l),Q(h);assert l<h and len(p)<=4
    while p and p[-1]==0:p.pop()
    if not p:return True
    if min(value(p,l),value(p,h))<0:return False
    if len(p)<=2:return True
    if len(p)==3:
        x=-p[1]/(2*p[2])
        return not (l<x<h and value(p,x)<0)
    a,b,c=3*p[3],2*p[2],p[1];d=b*b-4*a*c
    if d<0:return True
    for direction in [-1,1]:
        ra,rb=-b/(2*a),Q(direction)/(2*a)
        if surd_sign(ra-l,rb,d)<=0 or surd_sign(ra-h,rb,d)>=0:continue
        # Horner arithmetic in Q[sqrt(d)], avoiding uncertain root intervals.
        u=v=Q(0)
        for coefficient in reversed(p):u,v=u*ra+v*rb*d+coefficient,u*rb+v*ra
        if surd_sign(u,v,d)<0:return False
    return True
