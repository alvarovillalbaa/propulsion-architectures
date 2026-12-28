"""Verify the worst chord corner and a compatible coupled witness."""

from fractions import Fraction as Q
from itertools import product
from math import factorial

from audit_shared_pitch import angular_bounds, verify_fit
from run_chord import require, setting


def lower_sine(plan, inherited):
    p = sum(Q((-1)**j, (2*j+1)*5**(2*j+1)) for j in range(6))
    pi_lower = 16*p-Q(4,239)
    lower = {int(angle): Q(value) for angle, value in plan["sin_lower"].items()}
    upper = angular_bounds(inherited)
    for angle, cap in lower.items():
        x = angle*pi_lower/180
        sin_floor = sum((-1)**j*x**(2*j+1)/factorial(2*j+1) for j in range(4))
        require(0 < cap < sin_floor < upper[angle] and 0 < x < 1, "verified rational downward sine bounds")
    return lower


def audit(plan, inherited, before, saved, marker):
    require(all(saved[k] == v for k,v in marker.items()), "pinned chord closure marker")
    observed, shifted, moved = setting(plan, inherited, before)
    require({str(k): str(v) for k,v in shifted.items()} == saved["adjusted_speeds_rpm"], "same attaining speed placement")
    h, delta = map(Q, (inherited["speed_halfwidth_rpm"], inherited["frequency_halfwidth_Hz"]))
    a,b,c = plan["chord_rpm"]
    require(0 < a-h < a+h < b-h < b+h < c-h, "disjoint chord speed windows")
    f0,f1,f2 = (observed[plan["active_pitch_deg"]][rpm] for rpm in (a,b,c))
    require(delta < f0 < f2, "worst chord governed by minimum higher-endpoint weight")
    cases = {}
    for i,j,k in product((-h,h), repeat=3):
        x,y,z = ((rpm+d)**2 for rpm,d in zip((a,b,c),(i,j,k),strict=True))
        chord = ((z-y)*(f0-delta)**2 + (y-x)*(f2-delta)**2)/(z-x)
        cases[a+i,b+j,c+k] = max(Q(0),(chord-(f1+delta)**2)/2)
    lo, hi = map(Q, saved["speed_window_minimum_Hz_squared"])
    require(lo == min(cases.values()) == cases[shifted[a],shifted[b],shifted[c]],
            "lower chord at global weight-minimizing corner")
    upper = saved["attaining_fit"]
    speeds = list(map(Q, saved["knots_rpm"]))
    require(speeds == sorted({0, *(rpm for values in moved.values() for rpm in values)})
            and Q(upper["extra_Hz_squared"]) == hi, "same shifted union of knots and objective")
    checks = verify_fit(inherited, "coupled_printed", upper, moved, speeds, lower_sine(plan, inherited))
    require(Q(before["fits"]["coupled_rounded_outer"]["extra_Hz_squared"]) <= lo <= hi
            <= Q(before["fits"]["coupled_printed"]["extra_Hz_squared"]) and saved["exact"] == (lo == hi),
            "closed or tightened speed interval with retained predecessor")
    return {"status": "PASS", "counts": dict(checks), "speed_corners_checked": len(cases), "exact_minimum": lo == hi}
