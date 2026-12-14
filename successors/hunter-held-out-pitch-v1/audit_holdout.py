"""Verify held-out fits and extrema directly in the original coordinates."""

from collections import Counter
from fractions import Fraction as Q

from audit_chord import lower_sine
from audit_shared_pitch import angular_bounds, read_window
from run_holdout import constraints, read_observations, require


def verify(rows, values, dual, objective, free=False):
    a = list(map(Q, values))
    if not free:
        require(min(a) >= 0, "nonnegative original fit variables")
    seen = set()
    bound = Q(0)
    combined = [Q(0)]*len(a)
    for label, coefs, limit in rows:
        require(sum(x*c for x, c in zip(a, coefs, strict=True)) <= limit, "primal feasible at "+label)
        if label in dual:
            w = Q(dual[label])
            require(w > 0 and label not in seen, "positive unique dual weight")
            seen.add(label)
            bound += w*limit
            combined = [d+w*c for d, c in zip(combined, coefs, strict=True)]
    require(seen == dual.keys() and bound == sum(x*c for x, c in zip(a, objective, strict=True)),
            "dual objective agrees with the feasible solution")
    for c, expected in zip(combined, objective, strict=True):
        require(c == expected if free else c >= expected, "literal coefficient support")
    return a


def train_rows(plan, measured, held, arm):
    # Deliberately use a different dummy frequency for the request geometry.
    inputs = {p: m if p != held else {r: Q(2) for r in m} for p, m in measured.items()}
    speeds, indexes, base, n = constraints(plan, inputs, arm)
    rows = []
    for label, coefficients, limit in base:
        parts = label.split("/")
        if parts[0] in ("read_low", "read_high"):
            p, rpm = map(int, parts[1:])
            if p == held:
                continue
            f = measured[p][rpm]
            d, offset = map(Q, (plan["frequency_halfwidth_Hz"], plan["objective_offset_Hz_squared"]))
            width = Q(plan["speed_halfwidth_rpm"]) if arm == "coupled_rounded_outer" else Q(0)
            lo, hi, scale = read_window(f, rpm, width, d)
            require(limit == (offset-lo if parts[0] == "read_low" else hi+scale*offset), "literal donor frequency bounds")
        rows.append((label, coefficients, limit))
    return speeds, indexes, rows, n


def literal_pointing(rows, count, offset):
    shifted = [(label, a[1:], b-a[0]*offset) for label, a, b in rows]
    for j in range(count-1):
        c = [Q(0)]*(count-1)
        c[j] = -1
        shifted.append((f"nonnegative/{j}", c, Q(0)))
    return shifted


def audit_joint(inner, measured, pitch, printed, moved, saved, stats):
    configurations = {
        "printed": (Q(printed["fits"]["coupled_printed"]["extra_Hz_squared"]), {}),
        "independent_speed": (Q(moved["speed_window_minimum_Hz_squared"][1]),
                              {int(k): Q(v) for k,v in moved["adjusted_speeds_rpm"].items()}),
    }
    require(saved.keys() == configurations.keys(), "both registered joint reveal settings")
    offset = Q(inner["objective_offset_Hz_squared"])
    for scenario, (required, move) in configurations.items():
        altered = {move.get(r, r): f for r, f in measured[pitch].items()}
        placed = measured | {pitch: altered}
        speeds, indexes, rows, count = constraints(inner, placed, "coupled_printed")
        checked = []
        wanted = saved[scenario]
        for label, a, b in rows:
            tokens = label.split("/")
            allowed = required if tokens[0] in {"read_low", "read_high"} and int(tokens[1]) == pitch else 0
            checked.append((label, a, b+allowed))
        require(list(map(Q, wanted["knots_rpm"])) == speeds and
                Q(wanted["held_pitch_allowance_Hz_squared"]) == required, "same fixed donor and evaluation speed placements")
        point = verify(checked, wanted["fit"]["values"], wanted["fit"]["dual"], [1]+[0]*(count-1))
        extra = offset-point[0]
        require(extra == Q(wanted["additional_all_pitch_allowance_Hz_squared"])
                and wanted["inherits_exact_minimum"] == (extra == 0), "conditional joint feasibility audited")
        if extra == 0:
            delta = Q(inner["frequency_halfwidth_Hz"])
            for p, readings in placed.items():
                extension = required if p == pitch else 0
                for r, f in readings.items():
                    require((f-delta)**2-extension <= point[indexes[p][r]] <= (f+delta)**2+extension,
                            "raw donor displays and only the withheld joint extension")
        stats["joint_reveals"] += 1
        stats["joint_held_pitch_only_exact"] += extra == 0


def audit(correction, plan, printed, shifted, result, marker):
    require(all(result[k] == v for k, v in marker.items()), "same frozen prediction result")
    measured, retained = read_observations(plan["pitches_deg"])
    require(result["retained_source_rows"] == retained and set(result["folds"]) == set(map(str, measured)),
            "complete observation roster")
    angular_bounds(plan)
    lower_sine(correction, plan)
    inside = plan | {"sin_upper": correction["sin_lower"]}
    offset = Q(plan["objective_offset_Hz_squared"])
    stats = Counter()
    for pitch, frequencies in measured.items():
        fold = result["folds"][str(pitch)]
        boxes, totals = {}, {}
        for role, settings, arm in (("outer", plan, "coupled_rounded_outer"), ("inner", inside, "coupled_printed")):
            speeds, indexes, rows, count = train_rows(settings, measured, pitch, arm)
            require(speeds == fold["knots_rpm"], "same requested speed knots")
            trained = fold["fits"][role]
            values = verify(rows, trained["values"], trained["dual"], [1]+[0]*(count-1))
            e = totals[role] = offset-values[0]
            require(Q(trained["extra_Hz_squared"]) == e >= 0, "exact training fit allowance")
            stats["training_certificates"] += 1
            if e > 0:
                require(role not in fold["projections"], "missing raw donor fit abstains")
                continue
            fixed = literal_pointing(rows, count, offset)
            boxes[role] = {}
            for rpm in frequencies:
                saved = fold["projections"][role][str(rpm)]
                k = indexes[pitch][rpm]-1
                endpoints = []
                for sign, record in zip((-1, 1), saved, strict=True):
                    c = [0]*(count-1)
                    c[k] = sign
                    x = verify(fixed, record["values"], record["dual"], c, free=True)
                    require(x[k] == Q(record["ordinate_Hz_squared"]), "verified exact projected endpoint")
                    endpoints.append(x[k])
                    stats["endpoint_certificates"] += 1
                require(endpoints[0] <= endpoints[1], "ordered projection")
                boxes[role][rpm] = endpoints
        require(totals["outer"] <= totals["inner"], "nested training allowances")
        state = "training_excluded" if totals["outer"] > 0 else (
            "training_indeterminate" if totals["inner"] > 0 else "predictive_intervals")
        require(fold["status"] == state, "training exclusion and prediction status")
        stats[state] += 1
        for (r, f), row in zip(sorted(frequencies.items()), fold["held_out_rows"], strict=True):
            require(row["rpm"] == r and Q(row["observed_Hz"]) == f, "literal held reading supplied for scoring")
            status = "unscored"
            if state == "predictive_intervals":
                a, b = boxes["inner"][r]
                c, d = boxes["outer"][r]
                delta, half = map(Q, (plan["frequency_halfwidth_Hz"], plan["speed_halfwidth_rpm"]))
                lo, hi, _ = read_window(f, r, half, delta)
                require(c <= a <= b <= d, "inner and outer prediction enclosures nested")
                status = "compatible" if b >= (f-delta)**2 and a <= (f+delta)**2 else (
                    "excluded" if d < lo or c > hi else "indeterminate")
            require(row["status"] == status, "literal held-out display intersection")
            stats[f"held_{status}"] += 1
        if state == "predictive_intervals" and pitch == correction["active_pitch_deg"]:
            audit_joint(inside, measured, pitch, printed, shifted, fold["joint_reveal"], stats)
        else:
            require("joint_reveal" not in fold, "joint reveal only on the registered viable holdout")
    require(stats["training_certificates"] == 6 and
            sum(v for k, v in stats.items() if k.startswith("held_")) == 14, "complete pitch evaluation")
    return {"status": "PASS", "counts": dict(stats)}
