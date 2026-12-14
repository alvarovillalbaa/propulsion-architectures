"""Check literal speed corners, admissible curves and robust lower certificates."""

from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import combinations, product

from run_speed_window import joint, require


def literal_boxes(readings, windows, floors):
    result = {}
    for speed, x in windows.items():
        lower = [floors[speed]]
        upper = []
        if speed in readings:
            a, b = readings[speed]
            lower.append(a)
            upper.append(b)
        for a, b in combinations(sorted(readings), 2):
            if speed in (a, b):
                continue
            corner = [u+(q-k)*(v-u)/(z-k) for q, k, z, u, v in product(x, windows[a], windows[b], readings[a], readings[b])]
            if a < speed < b:
                lower.append(min(corner))
            else:
                upper.append(max(corner))
        require(upper and max(lower) <= min(upper), "finite literal ordinate enclosure")
        result[speed] = max(lower), min(upper)
    return result


def check_witness(card, measured, delta, width, counts):
    q = Q(card["q"])
    roster = sorted({rpm for _, rpm, _ in measured})
    witness = {s: [Q(chosen), Q(first), Q(second)] for s, chosen, first, second in card["readings"]}
    require(list(witness) == roster and len(card["readings"]) == len(roster), "one witness at every literal native speed")
    for rpm, (chosen, a, b) in witness.items():
        require(0 < chosen and abs(chosen-rpm) <= width and 0 <= a <= b, "chosen speed and ordered modes")
    for rank, rpm, frequency in measured:
        value = witness[rpm][rank]
        require(q*(frequency-delta)**2 <= value <= (frequency+delta)**2, "native reading allowance")
        counts["literal_readings_checked"] += 1
    entries = list(witness.values())
    for a, b, c in zip(entries, entries[1:], entries[2:]):
        x, y, z = (p[0]**2 for p in (a, b, c))
        require(x < y < z, "strictly ordered fitted speed knots")
        for j in (2, 3):
            u, v, w = (sum(p[1:j]) for p in (a, b, c))
            require((v-u)/(y-x) >= (w-v)/(z-y), "literal concavity for the first mode and trace")
            counts["secants_checked"] += 1


def check_dual(card, measured, delta, width, seed, counts):
    speeds = sorted({s for _, s, _ in measured})
    windows = {s: [(s-width)**2, (s+width)**2] for s in speeds}
    require(all(windows[a][1] < windows[b][0] for a, b in zip(speeds, speeds[1:])), "literal independence windows preserve speed order")
    tightened = {(rank, s): (seed*(f-delta)**2, (f+delta)**2) for rank, s, f in measured}
    first = literal_boxes({s: values for (rank, s), values in tightened.items() if rank == 1}, windows, dict.fromkeys(speeds, 0))
    trace = literal_boxes({s: (a+first[s][0], b+first[s][1]) for (rank, s), (a, b) in tightened.items() if rank == 2},
                          windows, {s: 2*pair[0] for s, pair in first.items()})
    require(card["ordinate_intervals"] == [{str(s): [str(a), str(b)] for s, (a, b) in d.items()} for d in (first, trace)],
            "same literal bounds on both sets of ordinates")
    facts = {"q_limit": ({"q": Q(1)}, Q(1))}
    for speed in speeds:
        facts[f"order_{speed}"] = ({(1, speed): Q(1), (2, speed): Q(-1)}, Q(0))
    for rank, speed, f in measured:
        facts[f"lower_{rank}_{speed}"] = ({"q": (f-delta)**2, (rank, speed): Q(-1)}, Q(0))
        facts[f"upper_{rank}_{speed}"] = ({(rank, speed): Q(1)}, (f+delta)**2)

    coefficients, optimum = Counter(), Q(0)
    for label, amount in card["dual_multipliers"].items():
        if label in facts:
            row, bound = facts[label]
        else:
            name, left, mid, right, side = label.split("_")
            a, b, c = map(int, (left, mid, right))
            require(a < b < c and name in ("first", "trace") and side in ("lo", "hi"), "correct literal relaxed chord address")
            corners = [(y-x)/(z-x) for x, y, z in product(windows[a], windows[b], windows[c])]
            lo, hi = min(corners), max(corners)
            box = first if name == "first" else trace
            if side == "lo":
                w = lo
                bound = (hi-lo)*max(0, box[a][1]-box[c][0])
            else:
                w = hi
                bound = (hi-lo)*max(0, box[c][1]-box[a][0])
            row = {(rank, s): val for rank, (s, val) in product((1,) if name == "first" else (1, 2),
                   ((a, 1-w), (b, Q(-1)), (c, w)))}
            counts["active_relaxed_chords_checked"] += 1
        price = Q(amount)
        require(price > 0, "positive multiplier on each active row")
        optimum += price*bound
        for key, coefficient in row.items():
            coefficients[key] += price*coefficient
        counts["dual_terms_checked"] += 1
    require(coefficients["q"] >= 1 and all(v >= 0 for k, v in coefficients.items() if k != "q") and optimum == Q(card["q"]),
            "literal positive linear combination excludes q above the reported bound")
    counts["relaxation_duals_checked"] += 1


def audit(plan, groups, prior, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()), "same pinned result")
    literal = {p: [] for p in groups}
    with (joint.SOURCE / "observations.csv").open(newline="") as stream:
        header, *rows = csv.reader(stream, strict=True)
        require(header == ["pitch_deg", "mode", "rpm", "observed_Hz", "hunter_Hz"], "original Hunter fields")
        for pitch, mode, speed, observed, _ in rows:
            if observed:
                literal[int(pitch)].append((int(mode), int(speed), Q(observed)))
    require(literal == groups and sum(map(len, literal.values())) == 23, "all original measured native speeds")
    text = plan["frequency_halfwidth_Hz"]
    delta, width = map(Q, (text, plan["independent_speed_halfwidth_rpm"]))
    require(saved["reading_windows"] == {"Hz": text, "rpm": plan["independent_speed_halfwidth_rpm"]}, "literal display allowances")
    counts = Counter()
    for (pitch, rows), fit in zip(sorted(literal.items()), saved["fits"], strict=True):
        old, = [r["joint"] for r in prior["fits"] if r["pitch_deg"] == pitch and r["frequency_halfwidth_Hz"] == text]
        seed = Q(old["q"])
        best, relax = fit["attainable"], fit["relaxation"]
        require(fit["pitch_deg"] == pitch and fit["observations"] == len(rows) and Q(fit["printed_speed_q"]) == seed
                and 0 < seed <= Q(best["q"]) <= Q(relax["q"]) <= 1, "same valid seed and nested bounds")
        check_witness(best, rows, delta, width, counts)
        if relax.get("normalization_limit"):
            require(Q(best["q"]) == Q(relax["q"]) == 1, "attained normalization limit")
        else:
            check_dual(relax, rows, delta, width, seed, counts)
        counts["pitches_checked"] += 1
    return {"status": "PASS", "counts": counts}
