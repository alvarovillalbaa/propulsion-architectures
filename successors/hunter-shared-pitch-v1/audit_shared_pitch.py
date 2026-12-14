"""Verify the primal curves, shared angular constraints and exact LP duals."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import factorial

from run_shared_pitch import ARMS, require


def angular_bounds(plan):
    p = sum(Q((-1)**j, (2*j+1)*5**(2*j+1)) for j in range(7))
    q = Q(1, 239)-Q(1, 3*239**3)
    pi_upper = 16*p-4*q
    bounds = {int(angle): Q(value) for angle, value in plan["sin_upper"].items()}
    for angle, cap in bounds.items():
        x = angle*pi_upper/180
        upper = sum((-1)**j*x**(2*j+1)/factorial(2*j+1) for j in range(5))
        require(0 < x < 1 and upper < cap, "rational upward sine enclosure from alternating series")
    return bounds


def read_window(f, rpm, width, delta):
    l, u = (f-delta)**2, (f+delta)**2
    t = Q(rpm*rpm, 3600)
    earlier = (Q(rpm)-width)**2/3600
    later = (Q(rpm)+width)**2/3600
    beta = t/earlier
    return min(l*t/later, l+earlier-t), max(u*beta, u+later-t), beta


def verify_fit(plan, arm, saved, measured, speeds, sin):
    coupled = arm in ("coupled_printed", "coupled_rounded_outer")
    width = Q(plan["speed_halfwidth_rpm"]) if arm == "coupled_rounded_outer" else Q(0)
    offset, delta = map(Q, (plan["objective_offset_Hz_squared"], plan["frequency_halfwidth_Hz"]))
    e = Q(saved["extra_Hz_squared"])
    solution = {"objective": offset-e}
    coords = {rpm: Q(rpm*rpm, 3600) for rpm in speeds}

    def node(pitch, rpm):
        return "zero" if rpm == 0 and arm != "independent" else (pitch, rpm)

    require(len(saved["ordinates_Hz_squared"]) == len(measured) and 0 <= e <= offset, "valid solution and objective")
    for pitch in measured:
        values = list(map(Q, saved["ordinates_Hz_squared"][str(pitch)]))
        for rpm, value in zip(speeds, values, strict=True):
            key = node(pitch, rpm)
            require(value >= 0 and solution.setdefault(key, value) == value, "nonnegative modes and common stationary value")

    combined = defaultdict(Q)
    dual = {label: Q(v) for label, v in saved["dual_multipliers"].items()}
    consumed = set()
    bound = Q(0)
    checks = Counter()

    def check(label, rhs, terms):
        nonlocal bound
        require(sum(solution[k]*v for k, v in terms) <= rhs, "literal shape feasibility "+label)
        checks["primal_inequalities"] += 1
        if label in dual:
            multiplier = dual[label]
            require(multiplier > 0, "positive active dual term")
            for name, coefficient in terms:
                combined[name] += multiplier*coefficient
            bound += multiplier*rhs
            consumed.add(label)
            checks["dual_terms"] += 1

    check("objective_cap", offset, [("objective", 1)])
    for pitch, frequencies in measured.items():
        for a,b in zip(speeds, speeds[1:]):
            check(f"slope/{pitch}/{a}/{b}", coords[b]-coords[a], [(node(pitch, a), 1), (node(pitch, b), -1)])
        for a,b,c in zip(speeds, speeds[1:], speeds[2:]):
            chord = (coords[c]-coords[a])
            left = (coords[c]-coords[b])/chord
            # The stored row uses the chord span as its common scaling.
            check(f"concave/{pitch}/{a}/{b}/{c}", 0,
                  [(node(pitch, a), left*chord), (node(pitch, b), -chord), (node(pitch, c), (1-left)*chord)])
        for rpm, frequency in frequencies.items():
            lower, upper, scale = read_window(frequency, rpm, width, delta)
            check(f"read_low/{pitch}/{rpm}", offset-lower, [("objective", 1), (node(pitch, rpm), -1)])
            check(f"read_high/{pitch}/{rpm}", upper+scale*offset, [("objective", scale), (node(pitch, rpm), 1)])
            checks["first_mode_readings"] += 1
    if coupled:
        for rpm in speeds[1:]:
            s = coords[rpm]
            for a,b in combinations(sorted(measured), 2):
                check(f"angle/{a}/{b}/{rpm}", s*sin[b-a], [(node(a, rpm), 1), (node(b, rpm), -1)])
                check(f"angle/{b}/{a}/{rpm}", s*sin[b-a], [(node(b, rpm), 1), (node(a, rpm), -1)])
            check(f"mid_pitch/{rpm}", 2*s*sin[20]**2,
                  [(node(0, rpm), 1), (node(40, rpm), 1), (node(20, rpm), -2)])
    require(checks["primal_inequalities"] == saved["inequalities"] and consumed == dual.keys()
            and all(combined[k] >= (k == "objective") for k in solution) and bound == solution["objective"],
            "exact dual optimum for the declared shape problem")
    return checks


def audit(plan, measured, retained, result, marker):
    require(all(result[key] == v for key, v in marker.items())
            and result["retained_source_rows"] == retained and set(result["fits"]) == set(ARMS),
            "pinned source and comparison arms")
    speeds = result["speeds_rpm"]
    require(speeds == sorted({0, *(rpm for values in measured.values() for rpm in values)}), "same union of speed knots")
    sin = angular_bounds(plan)
    counts = Counter()
    fits = result["fits"]
    for arm, saved in fits.items():
        counts.update(verify_fit(plan, arm, saved, measured, speeds, sin))
    independent, stationary, printed, outer = (Q(fits[arm]["extra_Hz_squared"]) for arm in ARMS)
    require(0 <= independent <= stationary <= printed and 0 <= outer <= printed,
            "coupling and speed-window bounds ordered")
    return {"status": "PASS", "counts": dict(counts), "sine_bounds_checked": len(sin)}
