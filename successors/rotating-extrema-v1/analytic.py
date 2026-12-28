"""Shared directed Decimal intervals and certified positive-series layer integrals.

These arithmetic/primitive formulas are shared by both BVP implementations.
No transcendental library rounding or external dependency is needed.
"""
from decimal import Context,Decimal,ROUND_CEILING,ROUND_FLOOR
from fractions import Fraction as Q
from functools import lru_cache
from math import comb,factorial

DOWN=Context(prec=100,rounding=ROUND_FLOOR,Emin=-999999,Emax=999999)
UP=Context(prec=100,rounding=ROUND_CEILING,Emin=-999999,Emax=999999)
TERMS=64


class I:
    __slots__=('lo','hi')
    def __init__(self,value=0):
        if isinstance(value,I):self.lo,self.hi=value.lo,value.hi;return
        q=Q(value);n,d=Decimal(q.numerator),Decimal(q.denominator)
        self.lo,self.hi=DOWN.divide(n,d),UP.divide(n,d)
    @classmethod
    def bounds(cls,low,high):
        x=cls();x.lo,x.hi=Decimal(low),Decimal(high)
        if not x.lo.is_finite() or not x.hi.is_finite() or x.lo>x.hi:raise ValueError('finite ordered interval required')
        return x
    def __add__(self,other):
        b=I(other);return I.bounds(DOWN.add(self.lo,b.lo),UP.add(self.hi,b.hi))
    __radd__=__add__
    def __neg__(self):return I.bounds(self.hi.copy_negate(),self.lo.copy_negate())
    def __sub__(self,other):return self+-I(other)
    def __rsub__(self,other):return I(other)+-self
    def __mul__(self,other):
        b=I(other);pairs=[(a,c) for a in (self.lo,self.hi) for c in (b.lo,b.hi)]
        return I.bounds(min(DOWN.multiply(a,c) for a,c in pairs),max(UP.multiply(a,c) for a,c in pairs))
    __rmul__=__mul__
    def __truediv__(self,other):
        b=I(other)
        if b.lo<=0<=b.hi:raise ValueError('interval division through zero')
        pairs=[(a,c) for a in (self.lo,self.hi) for c in (b.lo,b.hi)]
        return I.bounds(min(DOWN.divide(a,c) for a,c in pairs),max(UP.divide(a,c) for a,c in pairs))
    def __rtruediv__(self,other):return I(other)/self
    def __pow__(self,n):
        if type(n) is not int or n<0:raise ValueError('nonnegative integer power required')
        result=I(1);base=self
        while n:
            if n&1:result=result*base
            base=base*base;n//=2
        return result
    def dump(self):return ['0' if not x else str(x) for x in (self.lo,self.hi)]


def positive_series(v,shift):
    """sum v^k/(2k+shift)! with a geometric positive tail enclosure."""
    v=I(v)
    if v.lo<0 or shift not in (0,1,2):raise ValueError('positive series domain')
    term=I(Q(1,factorial(shift)));total=term
    for j in range(1,TERMS):
        term=term*v/((2*j+shift-1)*(2*j+shift));total=total+term
    next_term=term*v/((2*TERMS+shift-1)*(2*TERMS+shift))
    ratio=v/((2*TERMS+shift+1)*(2*TERMS+shift+2))
    if ratio.hi>=1:raise ValueError('positive series tail not contracted')
    tail=next_term/(1-ratio)
    return I.bounds(total.lo,UP.add(total.hi,tail.hi))


@lru_cache(maxsize=16384)
def dtn(EI,N,h):
    if EI<=0 or N<0 or h<=0:raise ValueError('positive layer domain required')
    if not N:return I(EI/h),I(EI/h),I(h/2)
    v=I(N/EI*h*h)
    c,s,f=[positive_series(v,k) for k in (0,1,2)]
    return I(EI/h)*c/s,I(EI/h)/s,I(h)*f/s


@lru_cache(maxsize=32768)
def right_moment(N,EI,h,j,low,high):
    """Integral low..high t^j*sinh(sqrt(N/EI)t)/sqrt(N/EI)dt."""
    a,b=low/h,high/h;v=I(N/EI*h*h);coefficient=I(1);total=I(0)
    for k in range(TERMS):
        power=2*k+j+2
        total=total+coefficient*I((b**power-a**power)/power)
        coefficient=coefficient*v/((2*k+2)*(2*k+3))
    ratio=v/((2*TERMS+2)*(2*TERMS+3))
    if ratio.hi>=1:raise ValueError('moment tail not contracted')
    tail=coefficient/(2*TERMS+j+2)/(1-ratio)
    return I(h**(j+2))*I.bounds(total.lo,UP.add(total.hi,tail.hi))


def local_moment(EI,N,h,u0,u1,j,low,high):
    if not 0<=low<=high<=h or j not in (0,1,2):raise ValueError('moment domain')
    if low==high:return I(0)
    def elementary(k):return I((high**(k+1)-low**(k+1))/(k+1))
    if not N:
        coefficients=[u0,(u1-u0)/h+I(h/(2*EI)),I(-Q(1)/(2*EI))]
        return sum((v*elementary(j+k) for k,v in enumerate(coefficients)),I(0))
    denom=I(h)*positive_series(I(N/EI*h*h),1)
    right=right_moment(N,EI,h,j,low,high)/denom
    left=sum(((-1)**k*comb(j,k)*h**(j-k)*right_moment(N,EI,h,k,h-high,h-low) for k in range(j+1)),I(0))/denom
    return (u0-I(1)/N)*left+(u1-I(1)/N)*right+elementary(j)/N


class Influence:
    def __init__(self,cells,nodes):
        if len(nodes)!=len(cells)+1:raise ValueError('node/layer closure')
        self.cells,self.nodes=cells,nodes;self.cache={};self.local={};self.prefix=[[I(0)] for _ in range(3)]
        for i,c in enumerate(cells):
            for j in range(3):self.prefix[j].append(self.prefix[j][-1]+self.cell_moment(i,j,Q(0),c['b']-c['a']))
    def cell_moment(self,i,j,low,high):
        key=(i,j,low,high)
        if key not in self.cache:
            c=self.cells[i];h=c['b']-c['a']
            for k in range(j+1):
                local_key=(i,k,low,high)
                if local_key not in self.local:self.local[local_key]=local_moment(c['EI'],c['N'],h,self.nodes[i],self.nodes[i+1],k,low,high)
            self.cache[key]=sum((comb(j,k)*c['a']**(j-k)*self.local[(i,k,low,high)] for k in range(j+1)),I(0))
        return self.cache[key]
    def cumulative(self,j,x):
        if x==0:return I(0)
        for i,c in enumerate(self.cells):
            if c['a']<=x<=c['b']:return self.prefix[j][i]+self.cell_moment(i,j,Q(0),x-c['a'])
        raise ValueError('coordinate outside influence')
    def value(self,x):return self.cumulative(0,x)
    def functional(self,loads):
        total=I(0)
        for q in loads:
            a,b,p0,p1=[q[k] for k in ('a','b','q0','q1')]
            d=(p1-p0)/(b-a);p=p0-d*a
            primitive=lambda x:p*x+d*x*x/2
            total=total+primitive(b)*self.value(b)-primitive(a)*self.value(a)
            total=total-p*(self.cumulative(1,b)-self.cumulative(1,a))-d/2*(self.cumulative(2,b)-self.cumulative(2,a))
        return total
