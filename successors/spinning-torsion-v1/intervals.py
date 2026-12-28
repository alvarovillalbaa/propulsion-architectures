"""Small directed Decimal kernel and bounded Taylor trigonometry, stdlib only."""
from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from math import factorial

LOW = Context(prec=60, rounding=ROUND_FLOOR)
HIGH = Context(prec=60, rounding=ROUND_CEILING)


def convert(value, up=False):
    q = F(value)
    return (HIGH if up else LOW).divide(D(q.numerator), D(q.denominator))


class I:
    def __init__(self, lo, hi=None):
        if isinstance(lo, I) and hi is None:
            self.lo, self.hi = lo.lo, lo.hi
        else:
            self.lo = convert(lo)
            self.hi = convert(lo if hi is None else hi, True)
        if not self.lo.is_finite() or not self.hi.is_finite() or self.lo > self.hi:
            raise ValueError('ordered finite interval required')

    def __add__(self, value):
        b = I(value)
        return I(LOW.add(self.lo,b.lo), HIGH.add(self.hi,b.hi))

    __radd__ = __add__

    def __neg__(self):
        return I(self.hi.copy_negate(), self.lo.copy_negate())

    def __sub__(self, value):
        return self + -I(value)

    def __rsub__(self, value):
        return I(value) + -self

    def __mul__(self, value):
        b = I(value)
        pairs = [(a,c) for a in (self.lo,self.hi) for c in (b.lo,b.hi)]
        return I(min(LOW.multiply(a,c) for a,c in pairs), max(HIGH.multiply(a,c) for a,c in pairs))

    __rmul__ = __mul__

    def __truediv__(self, value):
        b = I(value)
        if b.lo <= 0 <= b.hi:
            raise ValueError('division interval contains zero')
        return self * I(LOW.divide(D(1),b.hi), HIGH.divide(D(1),b.lo))

    def square(self):
        lower = D(0) if self.lo <= 0 <= self.hi else min(LOW.multiply(a,a) for a in (self.lo,self.hi))
        return I(lower, max(HIGH.multiply(a,a) for a in (self.lo,self.hi)))

    def sqrt(self):
        if self.lo < 0:
            raise ValueError('negative square root')
        # Decimal.sqrt is correctly rounded to nearest; adjacent values enclose it.
        a,b = LOW.sqrt(self.lo),HIGH.sqrt(self.hi)
        return I(max(D(0),LOW.next_minus(a)),HIGH.next_plus(b))

    def absmax(self):
        return max(self.lo.copy_abs(),self.hi.copy_abs())

    def dump(self):
        return [str(self.lo),str(self.hi)]


def pi_bounds():
    def atan(d,n):
        s = sum((F((-1)**k,(2*k+1)*d**(2*k+1)) for k in range(n)),F(0))
        e = F(1,(2*n+1)*d**(2*n+1))
        return (s,s+e) if n%2==0 else (s-e,s)
    a,b = atan(5,48),atan(239,16)
    return I(16*a[0]-4*b[1],16*a[1]-4*b[0])


def trig_point(value, cosine=False):
    """Taylor polynomial plus absolute Lagrange remainder for a rational point."""
    q = F(value)
    if abs(q) > 4:
        raise ValueError('trigonometric argument outside registered [-4,4]')
    x = I(q);x2 = x.square();term = I(1) if cosine else x
    result = term
    # 40 terms, degrees 78 or79; absolute next Taylor-order remainder.
    for k in range(1,40):
        a,b = (2*k-1,2*k) if cosine else (2*k,2*k+1)
        term = -term*x2/(a*b)
        result = result+term
    degree = 79 if cosine else 80
    remainder = abs(q)**degree/F(factorial(degree))
    result = result+I(-remainder,remainder)
    return I(max(D(-1),result.lo),min(D(1),result.hi))


def trig_box(value, cosine=False):
    x = I(value);mid = (F(x.lo)+F(x.hi))/2
    radius = (F(x.hi)-F(x.lo))/2
    center = trig_point(mid,cosine)
    result = center+I(-radius,radius)  # |sin'|,|cos'| <=1 globally.
    return I(max(D(-1),result.lo),min(D(1),result.hi))
