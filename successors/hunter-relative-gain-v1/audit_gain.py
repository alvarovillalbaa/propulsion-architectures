"""Rebuild measurements, normalized gap derivatives and the attaining curves."""

import csv
from fractions import Fraction as Q
from itertools import combinations
from math import comb

from audit_chord import lower_sine
from audit_shared_pitch import angular_bounds
from run_gain import require, shapes


def published(groups):
    observed = {}
    other = []
    with shapes.SOURCE.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["mode"] == "1" and row["observed_Hz"]:
                observed.setdefault(row["pitch_deg"], []).append((int(row["rpm"]), Q(row["observed_Hz"])))
            else:
                other.append(row)
    require(set(observed) == groups.keys() and all(sorted(v) == groups[k] for k, v in observed.items())
            and len(other) == 11, "same 14 first-mode readings and 11 retained comparisons")


def active_chord(common, groups, h, b, d):
    active = common["active_triplet_rpm"]
    require(all(v - u > 2 * h for u, v in zip(active, active[1:])), "disjoint active-chord reading windows")
    a, m, c = [n + b + shift for n, shift in zip(active, (h, -h, h), strict=True)]
    f0, f1, f2 = [dict(groups[str(common["active_pitch_deg"])])[n] + sign * d
                  for n, sign in zip(active, (-1, 1, -1), strict=True)]
    edges = (c * c - a * a, m * m - a * a)
    edges_d = (2 * (c - a), 2 * (m - a))
    k = (f0**2 - f1**2, f2**2 - f0**2)
    v = (f1 - f0, f0 - f2)
    n = sum(p * q for p, q in zip(k, edges, strict=True))
    n_d = sum(p * q for p, q in zip(k, edges_d, strict=True))
    den = 2 * sum(p * q for p, q in zip(v, edges, strict=True))
    den_d = 2 * sum(p * q for p, q in zip(v, edges_d, strict=True))
    require(den > 0 and f2 > f0 and 0 < a < m < c, "active chord gives the stated frequency floor")
    return n / den, (n_d * den - n * den_d) / den**2, den


def angular_expression(arm, groups, b, t, t_d, d, h):
    comparator = arm["comparator_pitch_rpm"]
    left, right = arm["two_readings_pitch_rpm"]
    n0, n1, n2 = [Q(row[1]) for row in (comparator, left, right)]
    f0, f1, f2 = [dict(groups[str(p)])[n] for p, n in (comparator, left, right)]
    if arm["bound"] == "interpolation":
        require(h == 0 and comparator[0] == 40 and left[0] == right[0] == 0
                and n1 < n0 < n2 and f1 < f2, "left and right 0-degree anchors")
        u, v, w = f1 - d + t, f0 + d + t, f2 - d + t
        orientation = 1
    else:
        require(arm["bound"] == "left_extrapolation" and comparator[0] == 0 and left[0] == right[0] == 40
                and n0 + h < n1 - h < n2 - h and min(f0, f2) - d > f1 + d,
                "left extrapolation governed by the high-low-high corners")
        n0, n1, n2 = n0 + h, n1 - h, n2 + h
        u, v, w = f0 - d + t, f1 + d + t, f2 - d + t
        orientation = -1
    x, a, c = (Q(speed + b, 60)**2 for speed in (n0, n1, n2))
    xd, ad, cd = (Q(speed + b, 1800) for speed in (n0, n1, n2))
    span = c - a
    dist = orientation * (x - a)
    weight = dist / span
    weight_d = (orientation * (xd - ad) - weight * (cd - ad)) / span
    gap = u**2 - v**2 + weight * (w**2 - (u if orientation == 1 else v)**2)
    tilt = (u - v) + weight * (w - (u if orientation == 1 else v))
    gap_d = 2 * t_d * tilt + weight_d * (w**2 - (u if orientation == 1 else v)**2)
    return gap / x, (gap_d * x - gap * xd) / x**2, x * span, 2 * tilt * span


def audit_lower(plan, common, groups, arm, saved):
    lo, hi = map(Q, common["shared_pitch_speed_offset_box_rpm"])
    tlo, thi = map(Q, common["shared_pitch_frequency_offset_box_Hz"])
    h, d = (Q(x) for x in (arm["independent_speed_halfwidth_rpm"], common["frequency_halfwidth_Hz"]))
    require(min(n + lo - h for rows in groups.values() for n, _ in rows) > 0
            and min(f + tlo - d for rows in groups.values() for _, f in rows) > 0, "positive corrected readings")
    for speed in (lo, hi):
        t, td, _ = active_chord(common, groups, h, speed, d)
        _, _, _, t_slope = angular_expression(arm, groups, speed, t, td, d, h)
        require(tlo <= t <= thi and t_slope > 0, "linear chord endpoints and positive affine frequency slope")
    t, td, _ = active_chord(common, groups, h, hi, d)
    raw, _, _, _ = angular_expression(arm, groups, hi, t, td, d, h)
    require(raw > 0 and raw == Q(saved["minimum_angle_40_multiplier"])
            and hi == Q(saved["common_speed_correction_rpm"])
            and t == Q(saved["common_frequency_correction_Hz"]), "same minimum 40-degree multiplier")

    coeff = list(map(Q, saved["derivative_numerator"]))
    degree = len(coeff) - 1
    require(degree == 5, "analytic quotient derivative has degree at most five")
    evaluations = 0
    for i in range(degree + 1):
        b = lo + i * (hi - lo) / degree
        t, td, D = active_chord(common, groups, h, b, d)
        _, deriv, span, _ = angular_expression(arm, groups, b, t, td, d, h)
        require(sum(k * b**n for n, k in enumerate(coeff)) == deriv * (D * span)**2,
                "reconstructed derivative matches rational formula")
        evaluations += 1

    cells = saved["derivative_certificates"]
    count = plan["slope_certificate_bins"]
    require(len(cells) == count, "fixed derivative coverage")
    for cell_no, cell in enumerate(cells):
        a = lo + cell_no * (hi - lo) / count
        b = lo + (cell_no + 1) * (hi - lo) / count
        values = list(map(Q, cell["bernstein"]))
        require((a, b) == tuple(map(Q, cell["speed_interval_rpm"]))
                and len(values) == degree + 1 and max(values) < 0, "strict negative bound throughout the speed interval")
        for i in range(degree + 1):
            s = Q(i, degree)
            x = a + s * (b - a)
            rhs = sum(v * comb(degree, j) * s**j * (1 - s)**(degree - j)
                      for j, v in enumerate(values))
            require(sum(k * x**j for j, k in enumerate(coeff)) == rhs,
                    "Bernstein and power representations agree on a determining grid")
            evaluations += 1
    return raw, evaluations


def audit_witness(common, groups, arm, gain, raw, b, t, witness, sine):
    h, d = (Q(x) for x in (arm["independent_speed_halfwidth_rpm"], common["frequency_halfwidth_Hz"]))
    by_id = {(int(p), n): f for p, rows in groups.items() for n, f in rows}
    points = {}
    for row in witness["placements"]:
        key = row["pitch_deg"], row["printed_rpm"]
        rpm = Q(row["corrected_rpm"])
        require(key in by_id and key not in points and abs(rpm - key[1] - b) <= h,
                "every observation uses an admitted display speed")
        points[key] = rpm
    knots = list(map(Q, witness["knots_rpm"]))
    require(points.keys() == by_id.keys() and knots == sorted({0, *points.values()}),
            "same union of corrected readings")
    lambdas = {int(angle): dict(zip(knots, map(Q, vals), strict=True))
               for angle, vals in witness["ordinates_Hz_squared"].items()}
    require(lambdas.keys() == {0, 20, 40} and len({row[0] for row in lambdas.values()}) == 1
            and all(value >= 0 for row in lambdas.values() for value in row.values()),
            "nonnegative curves and shared stationary value")
    checked = 0
    for (angle, printed), f in by_id.items():
        value = lambdas[angle][points[(angle, printed)]]
        require((f + t - d)**2 <= value <= (f + t + d)**2, "native corrected frequency interval")
        checked += 2
    for vals in lambdas.values():
        slopes = [3600 * (vals[v] - vals[u]) / (v**2 - u**2) for u, v in zip(knots, knots[1:])]
        require(min(slopes) >= -gain and all(a >= b for a, b in zip(slopes, slopes[1:])),
                "concavity and conservative slope scale")
        checked += 2 * len(slopes) - 1
    for n in knots[1:]:
        level = Q(n, 60)**2
        for a, b in combinations(sorted(lambdas), 2):
            bound = raw if b - a == 40 else gain * sine[20]
            require(abs(lambdas[a][n] - lambdas[b][n]) <= level * bound,
                    "all angular differences fit the symbolic relative gain")
            checked += 2
        require(lambdas[0][n] + lambdas[40][n] - 2 * lambdas[20][n] <= 2 * level * gain * sine[20]**2,
                "middle pitch fits the conservative projection condition")
        checked += 1
    require(witness["status"] == "attained" and Q(witness["extra_Hz_squared"]) == 0
            and witness["inequalities"] == checked + 1, "same attained shape certificate")
    return checked


def audit(plan, common, groups, shared, result, marker):
    require(all(result[key] == v for key, v in marker.items())
            and result["arms"].keys() == plan["arms"].keys(), "same frozen relative-gain comparison")
    published(groups)
    upper = angular_bounds(shared)
    lower = lower_sine(plan, shared)
    results = {}
    for name, arm in plan["arms"].items():
        row = result["arms"][name]
        saved = row["certificate"]
        raw, comparisons = audit_lower(plan, common, groups, arm, saved)
        gain = raw / upper[40]
        require((gain, raw / lower[40]) == tuple(map(Q, row["minimum_square_gain_ratio_interval"])),
                "same outward square-gain bracket")
        b, t = map(Q, (saved["common_speed_correction_rpm"], saved["common_frequency_correction_Hz"]))
        checked = audit_witness(common, groups, arm, gain, raw, b, t, row["witness"], lower)
        results[name] = {"status": "exact_symbolic", "minimum_angle_40_multiplier": raw,
                         "square_gain_ratio_interval": row["minimum_square_gain_ratio_interval"],
                         "derivative_comparisons": comparisons, "shape_inequalities": checked}
    return {"status": "PASS", "first_mode_readings": 14, "retained_source_rows": 11, "arms": results}
