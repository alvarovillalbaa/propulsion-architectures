"""Outward dyadic matrix exponentials and certified period-map tests."""

from fractions import Fraction as Q
from math import factorial
from typing import NamedTuple

BITS = 160
UNIT = 1 << BITS


class Bounds(NamedTuple):
    low: int
    high: int

    def __add__(self, other):
        return Bounds(self.low+other.low,self.high+other.high)

    def __neg__(self):
        return Bounds(-self.high,-self.low)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        p = (self.low*other.low,self.high*other.low,self.low*other.high,self.high*other.high)
        return Bounds(min(p)//UNIT,-(-max(p)//UNIT))

    def divide(self, divisor):
        return Bounds(self.low//divisor,-(-self.high//divisor))


def bound(value):
    value = Q(value)*UNIT
    lo,rem = divmod(value.numerator,value.denominator)
    return Bounds(lo,lo+bool(rem))


ZERO, ONE = bound(0),bound(1)


def identity(n):
    return [[ONE if i==j else ZERO for i in range(n)] for j in range(n)]


def multiply(a,b):
    columns = tuple(zip(*b))
    return [[sum((x*y for x,y in zip(row,col)),ZERO) for col in columns] for row in a]


def exponential(matrix, time, degree):
    norm = max(sum(map(abs,row)) for row in matrix)*time
    power = 1
    while norm/power > Q(1,2):
        power *= 2
    a = [[bound(x*time/power) for x in row] for row in matrix]
    term = total = identity(len(matrix))
    for k in range(1,degree+1):
        term = [[x.divide(k) for x in row] for row in multiply(term,a)]
        total = [[a+b for a,b in zip(r,c)] for r,c in zip(total,term)]
    tail = bound(2*(norm/power)**(degree+1)/factorial(degree+1)).high
    total = [[Bounds(x.low-tail,x.high+tail) for x in r] for r in total]
    for _ in range(power.bit_length()-1):
        total = multiply(total,total)
    return total


def characteristic(matrix):
    # Faddeev–LeVerrier recurrence for descending coefficients of det(zI-P).
    inner = identity(len(matrix))
    out = [ONE]
    for i in range(1,len(matrix)+1):
        current = multiply(matrix,inner)
        coefficient = -sum((r[j] for j,r in enumerate(current)),ZERO).divide(i)
        out.append(coefficient)
        for j,r in enumerate(current):
            r[j] += coefficient
        inner = current
    return out


def horner(coeffs, value):
    z = bound(value)
    result = ZERO
    for c in coeffs:
        result = result*z+c
    return result


def schur(coeffs):
    margins = []
    while len(coeffs)>1:
        head, foot = coeffs[0],coeffs[-1]
        margin = head.low-max(abs(foot.low),abs(foot.high))
        margins.append(margin)
        if margin<=0:
            return False,margins
        coeffs = [head*a-foot*b for a,b in zip(coeffs[:-1],reversed(coeffs))]
    return True,margins


def classify(coeffs, subdivisions=18):
    signs = {sign:horner(coeffs,sign) for sign in (-1,1)}
    growth = {}
    for sign,value in signs.items():
        if value.high>=0:
            continue
        lo,hi = Q(1),Q(2)
        while horner(coeffs, sign*hi).low <= 0:
            hi *= 2
            if hi>256:
                break
        if hi>256:
            growth[str(sign)] = [lo,None]
            continue
        for _ in range(subdivisions):
            mid = (lo+hi)/2
            test = horner(coeffs,sign*mid)
            if test.high<0:
                lo = mid
            elif test.low>0:
                hi = mid
            else:
                break
        growth[str(sign)] = [lo,hi]
    stable,margins = schur(coeffs)
    if stable and growth:
        raise ValueError("conflicting spectral certificates")
    result = "real_growth" if growth else "decay" if stable else "unresolved"
    return {"classification":result,"growing_multiplier_magnitude_bounds":growth,
            "p_at_unit_endpoints_dyadic":{str(k):v for k,v in signs.items()},"schur_margin_lower_dyadic":margins}
