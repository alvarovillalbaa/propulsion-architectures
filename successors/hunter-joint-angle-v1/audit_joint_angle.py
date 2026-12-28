"""Audit spectral shapes and bound certificates without importing the solver."""

import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from math import factorial

from run_chord import require
from run_shared_pitch import SOURCE


def same(a, b, message):
    require(json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str), message)


def verify_sines(plan):
    def atan(n, count):
        return sum(Q((-1)**j, (2*j+1) * n**(2*j+1)) for j in range(count))

    def sin(x, count):
        return sum((-1)**j * x**(2*j+1) / factorial(2*j+1) for j in range(count))

    p_low, p_high = 16*atan(5, 10) - 4*atan(239, 5), 16*atan(5, 11) - 4*atan(239, 4)
    for angle in (20, 40):
        a = str(angle)
        x, y = angle*p_low/180, angle*p_high/180
        require(0 < x < y < 1 and Q(plan["sin_lower"][a]) < sin(x, 10) <= sin(y, 11) < Q(plan["sin_upper"][a]),
                "both sine allowances enclose the exact angle coefficient")


@dataclass(frozen=True)
class Interval:
    low: Q
    high: Q

    def __add__(self, value):
        b = interval(value)
        return Interval(self.low+b.low, self.high+b.high)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.high, -self.low)

    def __sub__(self, value):
        return self + (-interval(value))

    def __rsub__(self, value):
        return interval(value) - self

    def __mul__(self, value):
        b = interval(value)
        corners = [x*y for x,y in product((self.low, self.high), (b.low, b.high))]
        return Interval(min(corners), max(corners))

    __rmul__ = __mul__

    def __truediv__(self, value):
        b = interval(value)
        require(b.low > 0, "positive factors and denominators throughout the speed box")
        return self * Interval(1/b.high, 1/b.low)

    def __rtruediv__(self, value):
        return interval(value) / self


def interval(x):
    return x if isinstance(x, Interval) else Interval(Q(x), Q(x))


def global_speed_bound(plan, readers):
    keys = [(40, 2, 1484), (20, 1, 1568), (20, 2, 1576), (20, 2, 2561), (20, 1, 4513)]
    same(plan["active_readings"], [list(k) for k in keys], "the analytic witness names the same five readings")
    h, delta = Q(plan["speed_width_rpm"]), Q(plan["frequency_width_Hz"])
    ranges = [(Q(r)-h, Q(r)+h) for _,_,r in keys]
    a,u,b,c,d = [Interval((lo/60)**2, (hi/60)**2) for lo,hi in ranges]
    require(all(i.high < j.low for i,j in zip((a,u,b,c,d), (u,b,c,d))), "five independent windows stay ordered")
    low_a, up_u, up_b, low_c, low_d = [(readers[k]+sign*delta)**2 for k,sign in zip(keys, (-1,1,1,-1,-1), strict=True)]
    sigma = Q(plan["sin_upper"]["20"])

    def obstruction(a,u,b,c,d):
        w = (b-a)/(c-a)
        q = (c-b)/(d-b)
        k = w*q
        r = d/u
        p = low_a-sigma*a
        return (p+w*(low_c-p)-up_b - k*(r*up_u-low_d))/(2+k*(1+r))

    value = obstruction(a,u,b,c,d)
    ca, db = c-a, d-b
    w, q, r, p = (b-a)/ca, (c-b)/db, d/u, low_a-sigma*a
    w_grad = [(b-c)/(ca*ca), 0, 1/ca, -(b-a)/(ca*ca), 0]
    q_grad = [0, 0, (c-d)/(db*db), 1/db, -(c-b)/(db*db)]
    r_grad = [0, -d/(u*u), 0, 0, 1/u]
    p_grad = [-sigma, 0, 0, 0, 0]
    signs = []
    for dw,dq,dr,dp in zip(w_grad,q_grad,r_grad,p_grad,strict=True):
        dk = dw*q + w*dq
        numerator = (1-w)*dp + dw*(low_c-p) - dk*(r*up_u-low_d+value*(1+r)) - w*q*dr*(up_u+value)
        require(numerator.low > 0 or numerator.high < 0, "strict derivative sign over the full independent-speed box")
        signs.append(-1 if numerator.low > 0 else 1)
    same(signs, plan["speed_corner_signs"], "certified minimizing corner directions")
    moved = {k: ranges[i][sign > 0] for i,(k,sign) in enumerate(zip(keys, signs, strict=True))}
    lower = obstruction(*[(moved[k]/60)**2 for k in keys])
    require(lower == min(obstruction(*[(r/60)**2 for r in corner]) for corner in product(*ranges)),
            "one minimizing corner among all 32 speed vertices")
    printed = obstruction(*[Q(k[2],60)**2 for k in keys])
    return moved, lower, printed


def readback():
    reading, computed = {}, {}
    with SOURCE.open(newline="") as stream:
        for r in csv.DictReader(stream):
            mode = int(r["mode"])
            if r["observed_Hz"]:
                key = int(r["pitch_deg"]), mode, int(r["rpm"])
                require(key not in reading, "unique source measures")
                reading[key] = Q(r["observed_Hz"])
            else:
                require(r["rpm"] == "0" and mode not in computed, "two distinct stationary computed modes")
                computed[mode] = Q(r["hunter_Hz"])
    return reading, computed


def layout(nodes, pitches):
    station = (-1, 0)
    return [(None, 0, 0), (station, 1, 0), (station, 2, 0)] + [
        (p, mode, r) for r in nodes[1:] for p in pitches for mode in (1, 2)]


def restriction_values(values, keys, nodes, pitches, readings, moved, allowance, offset, sine):
    co = dict(zip(keys, values, strict=True))
    x = {r: r*r / Q(3600) for r in nodes}
    slack = co[None, 0, 0]
    station = (-1, 0)

    def f(p, r, k):
        return co[p if r else station, k, r]

    def trace(p, r, k):
        return f(p, r, 1) if k == 1 else f(p, r, 1) + f(p, r, 2)

    result = {"allowance": slack - offset, "order/zero": f(0, 0, 1) - f(0, 0, 2)}
    for r in nodes[1:]:
        for p in pitches:
            result[f"order/{p}/{r}"] = f(p, r, 1)-f(p, r, 2)
            for other in pitches:
                if other != p:
                    for mode in (1, 2):
                        result[f"angle/{p}/{other}/{mode}/{r}"] = f(p, r, mode) - f(other, r, mode) - x[r]*sine[abs(p-other)]
        for k in (1, 2):
            result[f"midpoint/{k}/{r}"] = (trace(0, r, k) + trace(40, r, k) - 2*trace(20, r, k)
                                              - 2*k*x[r]*sine[20]**2)
    for p in pitches:
        for a, b in zip(nodes, nodes[1:]):
            distance = x[b] - x[a]
            for mode in (1, 2):
                result[f"slope/{p}/{mode}/{a}/{b}"] = -(f(p, b, mode) - f(p, a, mode) + distance)
        for a, b, c in zip(nodes, nodes[1:], nodes[2:]):
            for k in (1, 2):
                gap = (trace(p, c, k)-trace(p, b, k))*(x[b]-x[a]) - (trace(p, b, k)-trace(p, a, k))*(x[c]-x[b])
                result[f"concavity/{p}/{k}/{b}"] = gap
    for (p, mode, rpm), observed in readings.items():
        observed_low, observed_high = (observed-allowance)**2, (observed+allowance)**2
        value = f(p, moved.get((p, mode, rpm), rpm), mode)
        result[f"frequency_lower/{p}/{mode}/{rpm}"] = observed_low - value - (offset-slack)
        result[f"frequency_upper/{p}/{mode}/{rpm}"] = value - observed_high - (offset-slack)
    return result


def audit_arm(plan, readers, moved, cap, result, use_projections):
    nodes = sorted({Q(0), *(moved.get(k, Q(k[2])) for k in readers)})
    same(nodes, result["knots_rpm"], "all native asynchronous rpm knots")
    pitches = plan["pitch_deg"]
    variables = layout(nodes, pitches)
    width = Q(plan["frequency_width_Hz"])
    offset = Q(plan["squared_frequency_objective_offset"])

    def residuals(x):
        return restriction_values(x, variables, nodes, pitches, readers, moved, width, offset, cap)

    zeros = [0] * len(variables)
    constant = residuals(zeros)
    require(result["shape_inequalities"] == len(constant), "all shape constraints reconstructed")
    primary = result["minimum_certificate"]
    need_primal = Q(primary["primal"][0])
    optimum = offset - need_primal
    require(0 <= optimum and Q(result["extra_Hz_squared"]) == optimum, "accepted primary allowance")
    projected = result["stationary_endpoints"]
    require(set(projected) == ({"1/minimum", "1/maximum", "2/minimum", "2/maximum"} if use_projections else set()),
            "complete stationary projections")
    certs = [(primary, {0: Q(1)})]
    require(Q(primary["primary_multiplier"]) == 0, "primary objective has no secondary weight")
    for label, cert in projected.items():
        mode, role = label.split("/")
        j = int(mode)
        require(Q(cert["stationary_Hz_squared"]) == Q(cert["primal"][j]), "stationary endpoint reads exact witness ordinate")
        certs.append((cert, {j: Q(1 if role == "maximum" else -1), 0: Q(cert["primary_multiplier"])}))
    weights = []
    for cert, objective in certs:
        p = list(map(Q, cert["primal"]))
        require(len(p) == len(variables) and min(p) >= 0 and p[0] == need_primal
                and max(residuals(p).values()) <= 0, "all joint constraints hold on the certified primal")
        w = {name: Q(v) for name, v in cert["dual"].items()}
        require(all(v >= 0 for v in w.values()) and w.keys() <= constant.keys() and Q(cert["primary_multiplier"]) >= 0,
                "nonnegative, recognized dual weights")
        require(-sum(constant[n] * v for n, v in w.items()) == sum(p[j] * c for j, c in objective.items()),
                "primal and dual have identical exact objective values")
        weights.append(w)
    for i in range(len(variables)):
        e = zeros.copy()
        e[i] = 1
        shifts = residuals(e)
        for (_, objective), w in zip(certs, weights, strict=True):
            require(sum((shifts[n]-constant[n])*v for n,v in w.items()) >= objective.get(i, 0),
                    "dual dominates each nonnegative shape variable")
    return optimum, len(constant), len(certs)


def audit(plan, closure, previous, rounded, result, marker):
    require(all(result[k] == v for k, v in marker.items()), "same study identity")
    verify_sines(plan)
    readers, computed = readback()
    require(len(readers) == result["measured_rows"] == plan["reported_measured_rows"], "all measured rows scored")
    same({str(m): f for m, f in computed.items()}, result["computed_stationary_Hz"], "calculated frequencies retained separately")
    pitch = closure["active_pitch_deg"]
    triple = closure["chord_rpm"]
    earlier = {(pitch, 1, int(r)): Q(v) for r, v in rounded["adjusted_speeds_rpm"].items()}
    speed_width, freq_width = Q(plan["speed_width_rpm"]), Q(plan["frequency_width_Hz"])
    a, b, c = [readers[pitch, 1, speed] for speed in triple]

    def chord(rpms):
        left, mid, right = [v*v for v in rpms]
        w = (mid-left)/Q(right-left)
        return ((1-w)*(a-freq_width)**2 + w*(c-freq_width)**2 - (b+freq_width)**2)/2

    require(all(x+speed_width < y-speed_width for x,y in zip(triple, triple[1:])), "separated speed windows")
    require((c-freq_width)**2 > (a-freq_width)**2, "increasing extreme observations make the chord monotone")
    bounds = [(r-speed_width, r+speed_width) for r in triple]
    corners = [chord(p) for p in product(*bounds)]
    lower = chord([earlier[pitch, 1, r] for r in triple])
    require(lower == min(corners) == Q(rounded["speed_window_minimum_Hz_squared"][0]), "inherited first-mode corner closure")
    baseline = chord(triple)
    require(baseline == Q(previous["fits"]["coupled_printed"]["extra_Hz_squared"])
            == Q(result["inherited_printed_first_mode_minimum_Hz_squared"]), "same printed first-mode lower bound")
    require(set(result["arms"]) == {"printed_outer", "printed_inner", "shifted_inner"}, "complete joint comparison")
    moved, sharp_lower, sharp_printed = global_speed_bound(plan, readers)
    require(sharp_lower >= lower, "five-reading certificate improves the first-mode lower bound")
    summaries = {}
    for arm, card in result["arms"].items():
        chosen = moved if arm == "shifted_inner" else {}
        sine = {int(k): Q(v) for k,v in plan["sin_upper" if arm == "printed_outer" else "sin_lower"].items()}
        summaries[arm] = audit_arm(plan, readers, chosen, sine, card, not chosen)
    outer, inner, shifted = [summaries[key][0] for key in ("printed_outer", "printed_inner", "shifted_inner")]
    require(baseline <= sharp_printed == outer <= inner and sharp_lower <= min(inner, shifted), "valid joint comparison bounds")
    same(result["printed_minimum_Hz_squared"], [outer, inner], "accepted printed minimum bounds")
    same(result["rounded_minimum_Hz_squared"], [sharp_lower, min(inner, shifted)], "accepted complete speed-window bounds")
    endpoints = result["arms"]["printed_outer"]["stationary_endpoints"]
    stationary = {}
    for mode in (1, 2):
        lo, hi = [endpoints[f"{mode}/{side}"] for side in ("minimum", "maximum")]
        stationary[str(mode)] = [max(0, Q(lo["stationary_Hz_squared"])-Q(lo["primary_multiplier"])*(inner-outer)),
                                 Q(hi["stationary_Hz_squared"])+Q(hi["primary_multiplier"])*(inner-outer)]
    same(stationary, result["printed_stationary_optimum_outer_Hz_squared"], "stationary bounds across the exact sine budget")
    first = endpoints["1/maximum"]
    margin = outer + (computed[1]**2-Q(first["stationary_Hz_squared"]))/Q(first["primary_multiplier"])
    same(margin, result["printed_allowance_lower_bound_with_computed_first_stationary_Hz_squared"], "positive stationary constraint lower bound")
    return {"status": "PASS", "measured_rows_checked": len(readers), "speed_chord_corners_checked": len(corners),
            "joint_speed_corners_checked": 32, "full_speed_box_derivative_signs_checked": 5,
            "shape_inequalities_checked": sum(r[1] for r in summaries.values()),
            "primal_dual_pairs_checked": sum(r[2] for r in summaries.values())}
