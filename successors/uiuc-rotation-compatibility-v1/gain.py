"""Exact interval certificates for one common relative rotation multiplier."""

from fractions import Fraction as Q
from itertools import pairwise

from curves import envelopes


def common_knots(bands):
    return sorted({x for sides in bands.values() for band in sides for x in band.knots})


def value(poly, gain):
    a, b, c = poly
    return (c * gain + b) * gain + a


def minimum(poly, lo, hi):
    a, b, c = poly
    best = min(value(poly, lo), value(poly, hi))
    if c > 0:
        stationary = -b / (2 * c)
        if lo < stationary < hi:
            best = min(best, value(poly, stationary))
    return best


def gain_events(low, high, window, gain):
    a, b = window
    x = sorted({a, b} | {k for k in common_knots(low) if a < k < b})
    y = [k for k in common_knots(high) if a * gain[0] < k < b * gain[1]]
    cuts = sorted(set(gain) | {k / j for k in y for j in x if gain[0] < k / j < gain[1]})
    return x, y, cuts


def constraints(low, high, window, x_nodes, y_nodes, probe):
    a, b = window
    rows = []
    for channel, (L, U) in low.items():
        l, u = high[channel]
        for x in x_nodes:
            floor, ceiling = l.line(x * probe), u.line(x * probe)
            rows.append(((channel, "reference", "low_above_high", x), (-ceiling.offset, -ceiling.slope * x, L.at(x))))
            rows.append(((channel, "reference", "high_above_low", x), (floor.offset, floor.slope * x, -U.at(x))))
        for y in y_nodes:
            x = y / probe
            if a < x < b:
                floor, ceiling = L.line(x), U.line(x)
                rows.append(((channel, "scaled", "low_above_high", y), (-u.at(y), floor.slope * y, floor.offset)))
                rows.append(((channel, "scaled", "high_above_low", y), (l.at(y), -ceiling.slope * y, -ceiling.offset)))
    return rows


def common_curve(low, high, window, gain):
    a, b = window
    grid = sorted({a, b} | {x for x in common_knots(low) if a < x < b}
                  | {y / gain for y in common_knots(high) if a < y / gain < b})
    ordinates = {}
    for name, (floor, ceiling) in low.items():
        h_floor, h_ceiling = high[name]
        values = []
        for t in grid:
            lo = max(floor.at(t), h_floor.at(t * gain) / gain**2)
            hi = min(ceiling.at(t), h_ceiling.at(t * gain) / gain**2)
            if lo > hi:
                return None
            values.append((lo + hi) / 2)
        ordinates[name] = values
    return {"J": grid, "ordinates": ordinates}


def survey(pair, window, gains, allowance, robust, limits):
    low, high = [envelopes(run, allowance, robust) for run in pair]
    if common_curve(low, high, window, Q(1)) is not None:
        return {"status": "overlap", "gain": Q(1), "cells_visited": 0}
    x, y, cuts = gain_events(low, high, window, gains)
    covered = []
    visits = 0
    for left, right in pairwise(cuts):
        rows = constraints(low, high, window, x, y, (left + right) / 2)
        pending = [(left, right, 0)]
        while pending:
            lo, hi, depth = pending.pop()
            if visits == limits["max_cells"]:
                return {"status": "unresolved", "first_unresolved_gain_interval": [lo, hi],
                        "cells_visited": visits}
            visits += 1
            mid = (lo + hi) / 2
            active = [row for row in rows if value(row[1], mid) > 0]
            if not active:
                return {"status": "overlap", "gain": mid, "cells_visited": visits}
            blocking = [(minimum(poly, lo, hi), tag) for tag, poly in active]
            gap, tag = max(blocking)
            if gap > 0:
                covered.append({"gain_interval": [lo, hi], "constraint": tag, "positive_gap": gap})
            elif depth == limits["max_split_depth"]:
                return {"status": "unresolved", "first_unresolved_gain_interval": [lo, hi],
                        "cells_visited": visits}
            else:
                pending.extend(((mid, hi, depth + 1), (lo, mid, depth + 1)))
    return {"status": "excluded", "gain_events": len(cuts), "cells_visited": visits, "cover": covered}


def optimize(pair, window, gains, nominal, robust, settings):
    low, high = Q(0), nominal
    gain = Q(1)
    certificate = None
    probes = []

    def record(k, test):
        display = {"factor": k, "status": test["status"], "cells_visited": test["cells_visited"]}
        return display | {key: test[key] for key in ("first_unresolved_gain_interval", "gain") if key in test}

    for i in range(settings["factor_bisections"] + 1):
        mid = min(Q(1), high) if i == 0 else (low + high) / 2
        probe = survey(pair, window, gains, mid, robust, settings)
        probes.append(record(mid, probe))
        if probe["status"] == "excluded":
            low, certificate = mid, probe
        elif probe["status"] == "overlap":
            high, gain = mid, probe["gain"]
        else:
            break
    result = {"factor_interval": [low, high], "gain_at_upper": gain,
              "lower_certificate": certificate, "probes": probes}
    if not robust:
        bands = [envelopes(run, high, False) for run in pair]
        witness = common_curve(*bands, window, gain)
        if witness is None:
            raise ValueError("upper witness must lie inside both literal display bands")
        result["printed_coordinate_witness"] = witness
    return result
