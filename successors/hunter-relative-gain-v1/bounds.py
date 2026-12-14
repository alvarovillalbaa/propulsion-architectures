"""Exact rational functions for the two global angular lower bounds."""

from fractions import Fraction as Q
from itertools import zip_longest
from math import comb

import run_common_zero as source


def add(a, b):
    return tuple(x + y for x, y in zip_longest(a, b, fillvalue=0))


def mul(a, b):
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return tuple(out)


def scale(a, k):
    return tuple(k * x for x in a)


def sub(a, b):
    return add(a, scale(b, -1))


def derivative(a):
    return tuple(i * x for i, x in enumerate(a) if i)


def affine_sq(rpm):
    return Q(rpm, 60)**2, Q(2 * rpm, 3600), Q(1, 3600)


def squared_difference(high, low):
    return high**2 - low**2, 2 * (high - low)


def bernstein(poly, lo, hi):
    degree = len(poly) - 1
    local = [sum(poly[k] * comb(k, i) * lo**(k - i) * (hi - lo)**i
                 for k in range(i, degree + 1)) for i in range(degree + 1)]
    return tuple(sum(local[j] * Q(comb(i, j), comb(degree, j)) for j in range(i + 1))
                 for i in range(degree + 1))


def data(arm, groups, hz):
    h = Q(arm["independent_speed_halfwidth_rpm"])
    interp = arm["bound"] == "interpolation"
    p0, n0 = arm["comparator_pitch_rpm"]
    (p1, n1), (p2, n2) = arm["two_readings_pitch_rpm"]
    frequencies = [dict(groups[str(p)])[n] for p, n in ((p0, n0), (p1, n1), (p2, n2))]
    f0, f1, f2 = frequencies
    if interp:
        source.require(h == 0 and n1 < n0 < n2 and f2 > f1, "ordered printed interpolation")
        x, a, c = map(Q, (n0, n1, n2))
        delta = squared_difference(f1 - hz, f0 + hz)
        tilt = squared_difference(f2 - hz, f1 - hz)
    else:
        source.require(arm["bound"] == "left_extrapolation" and n0 + h < n1 - h < n2 + h
                       and min(f0, f2) - hz > f1 + hz, "ordered positive extrapolation")
        x, a, c = n0 + h, n1 - h, n2 + h
        delta = squared_difference(f0 - hz, f1 + hz)
        tilt = squared_difference(f2 - hz, f1 + hz)
    X, A, C = (affine_sq(rpm) for rpm in (x, a, c))
    span = sub(C, A)[:2]
    distance = (sub(X, A) if interp else sub(A, X))[:2]
    return X, span, distance, delta, tilt


def certify(plan, common_plan, groups, arm):
    lo, hi = map(Q, common_plan["shared_pitch_speed_offset_box_rpm"])
    tlo, thi = map(Q, common_plan["shared_pitch_frequency_offset_box_Hz"])
    hz = Q(common_plan["frequency_halfwidth_Hz"])
    h = Q(arm["independent_speed_halfwidth_rpm"])
    (N, sign_D), _, _ = source.frontier(common_plan, groups, h, hz)
    D = scale(sign_D, -1)
    source.require(min(n + lo - h for rows in groups.values() for n, _ in rows) > 0
                   and min(f + tlo - hz for rows in groups.values() for _, f in rows) > 0,
                   "positive corrected observations throughout the offset box")
    X, span, distance, base, second = data(arm, groups, hz)
    t_slope = add(scale(span, base[1]), scale(distance, second[1]))
    for b in (lo, hi):
        source.require(source.at(D, b) > 0 and source.at(span, b) > 0 and source.at(t_slope, b) > 0
                       and tlo <= source.at(N, b) / source.at(D, b) <= thi,
                       "valid active chord and increasing angular requirement in frequency offset")
    aggregate = add(scale(span, base[0]), scale(distance, second[0]))
    num = add(mul(aggregate, D), mul(t_slope, N))
    den = mul(mul(X, span), D)
    rate = sub(mul(derivative(num), den), mul(num, derivative(den)))
    count = plan["slope_certificate_bins"]
    records = []
    for i in range(count):
        a = lo + i * (hi - lo) / count
        b = lo + (i + 1) * (hi - lo) / count
        coefficients = bernstein(rate, a, b)
        source.require(max(coefficients) < 0, "strictly decreasing angular requirement in speed offset")
        records.append({"speed_interval_rpm": [a, b], "bernstein": coefficients})
    best = source.at(num, hi) / source.at(den, hi)
    source.require(best > 0, "positive angular perturbation threshold")
    return {"minimum_angle_40_multiplier": best, "common_speed_correction_rpm": hi,
            "common_frequency_correction_Hz": source.at(N, hi) / source.at(D, hi),
            "derivative_numerator": rate, "derivative_certificates": records}
