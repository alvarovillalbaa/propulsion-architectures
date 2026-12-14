"""Project first-mode shapes from other pitches and reveal target readings."""

import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
CLOSURE = HERE.with_name("hunter-shared-pitch-v1.1")
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-shared-pitch-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(CLOSURE))
import run_chord as closure
from run_chord import claim, digest, load, require
from run_shared_pitch import constraints, maximize_first, observe_bounds, read_observations


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    pin = plan["shared_pitch_receipt_sha256"]
    require(pin == digest(RECEIPT) and receipt["status"] == "PASS" and receipt["byte_identical_replays"] == 2,
            "verified shared-pitch studies")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, expected in sources.items():
        src = OWNER / path
        require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified input")
    correction, inherited, printed, method = closure.bind()
    before = CLOSURE / "results/study.json"
    proof = next(row for row in receipt["independent_audits"] if row["study_sha256"] == digest(before))
    require(proof["status"] == "PASS" and digest(closure.FREEZE) == proof["freeze_sha256"]
            and load(closure.FREEZE) == method, "same audited chord closure")
    shifted = load(before)
    files = ("protocol.json", "README.md", "run_holdout.py", "audit_holdout.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return correction, inherited, printed, shifted, freeze


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def training_matrix(plan, donor, held, requested, arm):
    # Dummy rows introduce only the requested speed knots. Their bounds are discarded.
    knots = donor | {held: dict.fromkeys(requested, Q(1))}
    speeds, indexes, rows, columns = constraints(plan, knots, arm)
    removed = (f"read_low/{held}/", f"read_high/{held}/")
    return speeds, indexes, [row for row in rows if not row[0].startswith(removed)], columns


def certificate(rows, columns):
    values, dual, _ = maximize_first(rows, columns)
    return {"values": values, "dual": {label: d for (label, _, _), d in zip(rows, dual, strict=True) if d}}


def fixed_matrix(rows, offset, columns):
    saved = [(k, a[1:], b-offset*a[0]) for k, a, b in rows]
    saved.extend((f"nonnegative/{j}", [-Q(i == j) for i in range(columns-1)], Q(0)) for j in range(columns-1))
    return saved


def project(fixed, reference, column, sign):
    n = len(reference)
    translated = [(k, [Q(0), *a, *(-v for v in a)], b-sum(x*y for x, y in zip(a, reference, strict=True)))
                  for k, a, b in fixed]
    link = [Q(1), *(Q(-sign) if j == column else Q(0) for j in range(n)),
            *(Q(sign) if j == column else Q(0) for j in range(n))]
    translated.append(("direction", link, Q(0)))
    raw, dual, _ = maximize_first(translated, 1 + 2*n)
    curve = [t+a-b for t, a, b in zip(reference, raw[1:1+n], raw[1+n:], strict=True)]
    require(dual[-1] >= 1 and raw[0] == sign*(curve[column]-reference[column]), "attained projection")
    multipliers = {label: d/dual[-1] for (label, _, _), d in zip(fixed, dual[:-1], strict=True) if d}
    return {"ordinate_Hz_squared": curve[column], "values": curve, "dual": multipliers}


def project_fold(plan, inner_plan, held, donor, requests):
    offset = Q(plan["objective_offset_Hz_squared"])
    fits = {}
    projected = {}
    for role, settings, arm in (("outer", plan, "coupled_rounded_outer"), ("inner", inner_plan, "coupled_printed")):
        speeds, indexes, rows, cols = training_matrix(settings, donor, held, requests, arm)
        fit = certificate(rows, cols)
        extra = offset-fit["values"][0]
        fits[role] = {"extra_Hz_squared": extra, **fit}
        if extra != 0:
            continue
        fixed = fixed_matrix(rows, offset, cols)
        reference = fit["values"][1:]
        projected[role] = {str(r): [project(fixed, reference, indexes[held][r]-1, sign) for sign in (-1, 1)]
                           for r in requests}
    status = "training_excluded" if fits["outer"]["extra_Hz_squared"] > 0 else (
        "predictive_intervals" if fits["inner"]["extra_Hz_squared"] == 0 else "training_indeterminate")
    return {"status": status, "knots_rpm": speeds, "fits": fits, "projections": projected}


def overlaps(first, second):
    return max(first[0], second[0]) <= min(first[1], second[1])


def score_readings(plan, projections, withheld):
    delta, width = map(Q, (plan["frequency_halfwidth_Hz"], plan["speed_halfwidth_rpm"]))
    scores = []
    for rpm, frequency in sorted(withheld.items()):
        inner, outer = ([r["ordinate_Hz_squared"] for r in projections[role][str(rpm)]] for role in ("inner", "outer"))
        raw = ((frequency-delta)**2, (frequency+delta)**2)
        low, high, _ = observe_bounds(frequency, rpm, width, delta)
        require(outer[0] <= inner[0] <= inner[1] <= outer[1], "inner and outer ordinate intervals ordered")
        status = "compatible" if overlaps(inner, raw) else "excluded" if not overlaps(outer, (low, high)) else "indeterminate"
        scores.append({"rpm": rpm, "observed_Hz": frequency, "status": status})
    return scores


def reveal(plan, measured, held, auxiliary):
    results = {}
    for label, (allowance, shifts) in auxiliary.items():
        shifted_test = {shifts.get(rpm, rpm): f for rpm, f in measured[held].items()}
        placed = measured | {held: shifted_test}
        speeds, _, rows, columns = constraints(plan, placed, "coupled_printed")
        target = (f"read_low/{held}/", f"read_high/{held}/")
        expanded = [(k, a, b+allowance if k.startswith(target) else b) for k, a, b in rows]
        fit = certificate(expanded, columns)
        residual = Q(plan["objective_offset_Hz_squared"])-fit["values"][0]
        results[label] = {"knots_rpm": speeds, "held_pitch_allowance_Hz_squared": allowance,
                          "additional_all_pitch_allowance_Hz_squared": residual,
                          "inherits_exact_minimum": residual == 0, "fit": fit}
    return results


def build(correction, plan, printed, shifted, marker):
    measured, retained = read_observations(plan["pitches_deg"])
    inner = plan | {"sin_upper": correction["sin_lower"]}
    folds = {}
    for pitch, withheld in sorted(measured.items()):
        donors = {p: m for p, m in measured.items() if p != pitch}
        fold = project_fold(plan, inner, pitch, donors, sorted(withheld))
        fold["held_out_rows"] = [{"rpm": r, "observed_Hz": f, "status": "unscored"} for r, f in sorted(withheld.items())]
        if fold["status"] == "predictive_intervals":
            fold["held_out_rows"] = score_readings(plan, fold["projections"], withheld)
            if pitch == correction["active_pitch_deg"]:
                require(shifted["exact"], "pinned full speed-window lower bound")
                auxiliary = {"printed": (Q(printed["fits"]["coupled_printed"]["extra_Hz_squared"]), {}),
                             "independent_speed": (Q(shifted["speed_window_minimum_Hz_squared"][0]),
                                                   {int(k): Q(v) for k, v in shifted["adjusted_speeds_rpm"].items()})}
                fold["joint_reveal"] = reveal(inner, measured, pitch, auxiliary)
        folds[str(pitch)] = fold
        print(f"Checked {pitch} degree holdout: {fold['status']}", file=sys.stderr, flush=True)
    return marker | {"folds": folds, "retained_source_rows": retained}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh held-out pitch study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(load(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned held-out pitch freeze")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        serialized = encode(build(*inputs, marker))
        with study.open("xb") as file:
            file.write(serialized)
        print(digest(study))
        return
    require(load(first) == marker and digest(study) == args.study_sha256, "pinned held-out pitch outcome")
    if args.action == "replay":
        require(study.read_bytes() == encode(build(*inputs, marker)), "byte-identical held-out pitch replay")
        print(args.study_sha256)
    else:
        from audit_holdout import audit
        sys.stdout.buffer.write(encode(audit(*inputs, load(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
