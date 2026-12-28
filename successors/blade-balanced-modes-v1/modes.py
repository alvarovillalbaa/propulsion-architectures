"""Exact stationary continuum bounds in curvature coordinates."""

from fractions import Fraction as Q
from itertools import accumulate, pairwise
from math import isqrt, lcm


def moments(profile, a=Q(0), b=Q(1)):
    integrals = [Q(0) for _ in range(5)]
    for left, right, density in profile:
        lo, hi = max(left, a), min(right, b)
        if hi > lo:
            for power in range(1, 6):
                integrals[power - 1] += density * (hi**power - lo**power) / power
    return integrals


def product_integral(first, second, mass_moments):
    return sum(ci * cj * mass_moments[i + j]
               for i, ci in enumerate(first) for j, cj in enumerate(second))


def compressed_matrix(profile, n):
    h = Q(1, n)
    nodes = [i * h for i in range(n + 1)]
    cells = [moments(profile, a, b) for a, b in pairwise(nodes)]
    tails = [list(reversed(list(accumulate(reversed(column), initial=Q(0)))))
             for column in zip(*cells)]
    completed = [(-h * (a + b) / 2, h) for a, b in pairwise(nodes)]
    matrix = [[Q(0)] * n for _ in range(n)]
    for j, a in enumerate(nodes[:-1]):
        partial = (a * a / 2, -a, Q(1, 2))
        after = [column[j + 1] for column in tails]
        for i in range(j + 1):
            first = partial if i == j else completed[i]
            entry = (product_integral(first, partial, cells[j])
                     + product_integral(completed[i], completed[j], after)) / h
            matrix[i][j] = matrix[j][i] = entry
    return matrix


def certificate(profile, n, iterations, trial_scale):
    matrix = compressed_matrix(profile, n)
    denominator = lcm(*(value.denominator for row in matrix for value in row))
    integer_matrix = [[int(value * denominator) for value in row] for row in matrix]
    trial = [1] * n
    for _ in range(iterations):
        image = [sum(a * b for a, b in zip(row, trial, strict=True)) for row in integer_matrix]
        largest = max(image)
        trial = [max(1, value * trial_scale // largest) for value in image]

    image = [sum(a * b for a, b in zip(row, trial, strict=True)) for row in integer_matrix]
    ritz = Q(sum(a * b for a, b in zip(trial, image, strict=True)),
             denominator * sum(a * a for a in trial))
    row_bound = max(Q(value, denominator * coord) for value, coord in zip(image, trial, strict=True))
    trace = moments(profile)[3] / 3
    residual = trace - sum(matrix[i][i] for i in range(n))
    if not 0 < ritz <= row_bound or residual < 0:
        raise ValueError("invalid positive operator certificate")
    return {"cells": n, "positive_trial": trial, "ritz_lower": ritz,
            "compression_upper": row_bound, "omitted_trace": residual,
            "inverse_frequency_squared": [ritz, row_bound + residual]}


def outward_sqrt(lower, upper, scale):
    """Bound a nonnegative square root on a rational display grid."""
    low = lower * scale**2
    high = upper * scale**2
    lo = isqrt(low.numerator // low.denominator)
    hi = isqrt(high.numerator // high.denominator)
    return [lo, hi + (hi * hi < high)]


def frequency_display(lo, hi, scale, pi, frequency_factor):
    return outward_sqrt(frequency_factor / (4 * pi[1]**2 * hi),
                        frequency_factor / (4 * pi[0]**2 * lo), scale)


def spin_prefix(slower, faster, scale, pi, frequency_factor):
    lo_slow = slower["stationary"][-1]["inverse_frequency_squared"][0]
    hi_fast = faster["stationary"][-1]["inverse_frequency_squared"][1]
    result = {"slower": slower["profile"], "faster": faster["profile"],
              "stationary_order_certified": lo_slow > hi_fast}
    if lo_slow > hi_fast:
        kappa = (lo_slow / hi_fast - 1) / slower["geometric_stiffness_trace"]
        rpm2 = 900 * frequency_factor * kappa
        result["kappa_strict_upper"] = kappa
        result["strict_rpm_upper_display_units"] = outward_sqrt(rpm2 / pi[1]**2, rpm2 / pi[0]**2, scale)
    return result
