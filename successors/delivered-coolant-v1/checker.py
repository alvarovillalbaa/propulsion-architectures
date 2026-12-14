"""Decimal80 arithmetic cross-check; dispatch/inventory recurrence is shared.

Uses the parent's separate rational interpolation and independent exponential.
This is not an independent implementation of the new event/state model.
"""

from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from types import SimpleNamespace
import dispatch as model

r = model.module('delivered_reference_thermal', model.HERE.parent / 'continuous-coolant-v1/reference.py')
LOW = Context(prec=80, rounding=ROUND_FLOOR)
HIGH = Context(prec=80, rounding=ROUND_CEILING)
ZERO = (D(0), D(0))
ONE = (D(1), D(1))


def point(x):
    value = D.from_float(x) if isinstance(x, float) else D(x)
    if not value.is_finite(): raise ValueError('finite input required')
    return value, value


def rational(x): return r.q(x)
def add(a, b): return LOW.add(a[0], b[0]), HIGH.add(a[1], b[1])
def sub(a, b): return LOW.subtract(a[0], b[1]), HIGH.subtract(a[1], b[0])
def mul(a, b): return min(LOW.multiply(x, y) for x in a for y in b), max(HIGH.multiply(x, y) for x in a for y in b)
def div(a, b):
    if b[0] <= 0: raise ValueError('positive denominator required')
    return mul(a, (LOW.divide(D(1), b[1]), HIGH.divide(D(1), b[0])))
def intersect(a, b):
    result = max(a[0], b[0]), min(a[1], b[1])
    if result[0] > result[1]: raise ValueError('reference empty intersection')
    return result
def nonnegative(a): return intersect(a, (D(0), max(D(0), a[1])))
def prepared(card): return {k: [(F(x), F(y)) for x, y in v['points']] for k, v in card['efficiency_maps'].items()}
def map_range(points, x):
    lo, hi = intersect(x, (D(0), D(1)))
    a, b = r.power.extrema(points, F(lo), F(hi))
    return rational(a)[0], rational(b)[1]
def demand(maps, p, peak, aux):
    product = ONE
    for name in ('transmission', 'motor', 'inverter'): product = mul(product, map_range(maps[name], div(p, peak)))
    return div(mul(p, add(ONE, aux)), product)
def advance(lower, upper, d0, d1, box, rating, ramp, h):
    sl, su = min(lower, d0[0], rating[0]), min(upper, d0[1], rating[1])
    floor = min(box[0], rating[0])
    fl, fu = min(sl, floor), min(box[1], rating[1], HIGH.add(su, HIGH.multiply(ramp[1], h[1])))
    el, eu = min(floor, LOW.add(sl, LOW.multiply(ramp[0], h[0]))), min(d1[1], rating[1], HIGH.add(su, HIGH.multiply(ramp[1], h[1])))
    return (fl, fu), (el, eu), (sl, su)


ops = SimpleNamespace(LOW=LOW, HIGH=HIGH, ZERO=ZERO, ONE=ONE, point=point, rational=rational,
                      add=add, sub=sub, mul=mul, div=div, intersect=intersect, nonnegative=nonnegative,
                      prepared=prepared, map_range=map_range, demand=demand, advance=advance)


def weights(h, capacity, conductance):
    # These coefficients are exact source points apart from the rounded duration.
    a = r.coefficients(F(h[0]), F(capacity[0]), F(conductance[0]))
    z = r.coefficients(F(h[1]), F(capacity[1]), F(conductance[1]))
    return tuple((min(x[0], y[0]), max(x[1], y[1])) for x, y in zip(a, z))


def step(start, heat, ambient, h, capacity, conductance, w):
    e, c, k, remainder = w
    equilibrium = add(ambient, div(heat, conductance))
    end = add(mul(e, start), mul(c, equilibrium))
    integral = add(mul(k, start), mul(remainder, equilibrium))
    rejected = mul(conductance, sub(integral, mul(ambient, h)))
    return {'end': end, 'rejected': rejected, 'peak': (max(start[0], end[0]), max(start[1], end[1]))}


thermal = SimpleNamespace(weights=weights, step=step)


def solve(mission, card, design, factor):
    return model.solve(mission, card, design, factor, (ops, thermal))
