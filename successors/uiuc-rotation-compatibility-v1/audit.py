"""Rebuild display bands from segment hulls and prove each gain certificate."""

from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations, pairwise

from curves import Band, Line
from study import require


def parse_tables(raw):
    rows = {}
    for name, path in raw.items():
        header, *body = path.read_text(encoding="ascii").splitlines()
        require(header.split() == ["J", "CT", "CP", "eta"], "same published headers")
        lexemes = [tuple(map(Decimal, line.split())) for line in body if line.strip()]
        require(all(len(row) == 4 and all(v.is_finite() for v in row) for row in lexemes),
                "read every signed source column")
        coords = [Q(row[0]) for row in lexemes]
        require(min(coords) >= 0 and all(a < b for a, b in pairwise(coords)), "ordered source J")
        values = {key: [(Q(row[i]), Q(Decimal(5).scaleb(row[i].as_tuple().exponent - 1)))
                        for row in lexemes] for i, key in enumerate(("CT", "CP"), 1)}
        boxes = [(j - half, j + half) for j, half in
                 zip(coords, (Q(Decimal(5).scaleb(row[0].as_tuple().exponent - 1)) for row in lexemes), strict=True)]
        rows[name] = coords, boxes, values
    return rows


def polyline(coords, values):
    return Band([(a, b, Line.through(a, b, y, z))
                 for (a, b), (y, z) in zip(pairwise(coords), pairwise(values), strict=True)])


def hull_envelope(boxes, values, upper):
    require(all(b < c for (_, b), (c, _) in pairwise(boxes)), "non-overlapping source J intervals")
    edge_list = [(a, b, Line(y, Q(0))) for (a, b), y in zip(boxes, values, strict=True)]
    for ((a, b), (c, d)), (v, w) in zip(pairwise(boxes), pairwise(values), strict=True):
        edge_list.extend(((a, c, Line.through(a, c, v, w)), (b, d, Line.through(b, d, v, w))))
    lo, hi = boxes[0][1], boxes[-1][0]
    cuts = sorted({lo, hi} | {x for a, b, _ in edge_list for x in (a, b) if lo < x < hi})
    extreme = max if upper else min
    pieces = []
    for a, b in pairwise(cuts):
        values = [line for p, q, line in edge_list if p <= a and b <= q]
        ends = {a, b}
        for u, v in combinations(values, 2):
            dl, dr = u.at(a) - v.at(a), u.at(b) - v.at(b)
            if dl * dr < 0:
                ends.add(a + dl * (b - a) / (dl - dr))
        for x, y in pairwise(sorted(ends)):
            pieces.append((x, y, extreme(values, key=lambda line: line.at((x + y) / 2))))
    return Band(pieces)


def audit_bands(run, factor, robust):
    coords, boxes, rows = run
    found = {}
    for channel, values in rows.items():
        sides = []
        for sign in (-1, 1):
            at = [center + sign * half * factor for center, half in values]
            sides.append(hull_envelope(boxes, at, sign == 1) if robust else polyline(coords, at))
        found[channel] = sides
    return found


def compute_nominal(first, second, window):
    x0, _, L = first
    x1, _, H = second
    a, b = window
    grid = sorted({a, b} | {x for x in [*x0, *x1] if a < x < b})
    best = None
    for channel in L:
        lm, lw = [polyline(x0, v) for v in zip(*L[channel], strict=True)]
        hm, hw = [polyline(x1, v) for v in zip(*H[channel], strict=True)]
        for x in grid:
            row = (abs(lm.at(x) - hm.at(x)) / (lw.at(x) + hw.at(x)), channel, x)
            best = row if best is None else max(best, row)
    return best


def quadratic_minimum(left, center, right):
    fall = right - left
    curv = 2 * (left + right - 2 * center)
    slope = fall - curv
    if curv > 0 and -2 * curv < slope < 0:
        return min(left, right, left - slope**2 / (4 * curv))
    return min(left, right)


def verify_gap(cell, bands, window):
    lo, hi = map(Q, cell["gain_interval"])
    channel, space, side, q = cell["constraint"]
    q = Q(q)
    a, b = window
    lows, highs = [entry[channel] for entry in bands]
    if side == "low_above_high":
        low, high, sign = lows[0], highs[1], 1
    else:
        require(side == "high_above_low", "registered directional inequality")
        low, high, sign = lows[1], highs[0], -1

    if space == "reference":
        require(a <= q <= b, "fixed knot in registered strip")
        extra = [x / q for x in high.knots if lo * q < x < hi * q]

        def at(g):
            return sign * (g**2 * low.at(q) - high.at(q * g))
    else:
        require(space == "scaled" and a <= q / hi <= q / lo <= b, "moving knot stays within the strip")
        extra = [q / x for x in low.knots if q / hi < x < q / lo]

        def at(g):
            return sign * (g**2 * low.at(q / g) - high.at(q))

    cuts = sorted({lo, hi, *extra})
    minimum = min(quadratic_minimum(at(p), at((p + q) / 2), at(q)) for p, q in pairwise(cuts))
    require(minimum == Q(cell["positive_gap"]) > 0, "positive gap throughout each excluded gain cell")
    return len(cuts) - 1


def audit_cover(certificate, bands, window, gains):
    after = gains[0]
    count = 0
    for row in certificate["cover"]:
        lo, hi = map(Q, row["gain_interval"])
        require(lo == after and lo < hi <= gains[1], "complete ordered gain partition")
        count += verify_gap(row, bands, window)
        after = hi
    require(after == gains[1] and certificate["status"] == "excluded", "gain range completely excluded")
    return count


def audit_upper(saved, bands, gain, window, robust):
    a, b = window
    witness = saved.get("printed_coordinate_witness")
    if not robust:
        coords = list(map(Q, witness["J"]))
        require(coords[0] == a and coords[-1] == b and all(x < y for x, y in pairwise(coords))
                and witness["ordinates"].keys() == bands[0].keys(), "ordered common literal-band witness")
    else:
        require(witness is None, "pointwise outer overlap carries no fixed-coordinate witness")
        coords = [a, b]
    checked = 0
    for channel in bands[0]:
        (L, U), (H, V) = [entry[channel] for entry in bands]
        xs = sorted(set(coords) | {k for band in (L, U) for k in band.knots if a < k < b}
                    | {k / gain for band in (H, V) for k in band.knots if a * gain < k < b * gain})
        if not robust:
            shape = polyline(coords, list(map(Q, witness["ordinates"][channel])))
        for x in xs:
            left = max(L.at(x), H.at(gain * x) / gain**2)
            right = min(U.at(x), V.at(gain * x) / gain**2)
            if robust:
                require(left <= right, "certified pointwise outer overlap")
            else:
                require(left <= shape.at(x) <= right, "literal supplied curve lies within both bands")
        checked += len(xs)
    return checked


def audit(plan, selection, raw, result, marker):
    require(all(result[key] == v for key, v in marker.items()), "same study and freeze")
    rows = parse_tables(raw)
    counts = {name: len(row[0]) for name, row in rows.items()}
    require(counts == result["runs"] and sum(counts.values()) == plan["expected_numeric_rows"],
            "independent parser recovered all numeric rows")
    gains = tuple(map(Q, plan["rotation_multiplier"]))
    require(result["pairs"].keys() == {row["id"] for row in selection}, "all selected pairs represented")
    summary = {}
    for pair in selection:
        saved = result["pairs"][pair["id"]]
        require(saved["original_runs"] == pair["runs"], "same reference and scaled run")
        low, high = (rows[name] for name in pair["runs"])
        interval = (max(low[1][0][1], high[1][0][1] / gains[0]),
                    min(low[1][-1][0], high[1][-1][0] / gains[1]))
        require(interval == tuple(map(Q, saved["fixed_window"])), "same guaranteed common support at every gain")
        nominal = saved["gain_one_printed"]
        require(compute_nominal(low, high, interval) == (Q(nominal["factor"]), nominal["channel"], Q(nominal["J"])),
                "same no-correction reference on the same J strip")
        info = {}
        for key in ("printed_J", "outer_J"):
            record = saved[key]
            a, b = map(Q, record["factor_interval"])
            g = Q(record["gain_at_upper"])
            require(0 <= a <= b <= Q(nominal["factor"]) and gains[0] <= g <= gains[-1], "ordered factor and gain bounds")
            robust = key == "outer_J"
            lower = record["lower_certificate"]
            require(a == 0 if lower is None else a > 0, "every positive lower bound has an exclusion cover")
            excluded = 0 if lower is None else audit_cover(
                lower, tuple(audit_bands(run, a, robust) for run in (low, high)), interval, gains,
            )
            points = audit_upper(record, tuple(audit_bands(run, b, robust) for run in (low, high)),
                                 g, interval, robust)
            info[key] = {"factor_interval": [a, b], "gain_at_upper": g, "exclusion_intervals": excluded,
                         "upper_knots_checked": points}
        require(info["outer_J"]["factor_interval"][0] <= info["printed_J"]["factor_interval"][1],
                "outer exclusion and literal witness give ordered bounds")
        summary[pair["id"]] = info
    return {"status": "PASS", "signed_source_rows": sum(counts.values()), "pairs": summary}
