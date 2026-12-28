"""Certify shared-pitch bounds on the lowest pair of Hunter modes."""

import argparse
import csv
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path
import sys

from sparse import Tableau

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-shared-pitch-v1.1")
SOURCE = HERE.with_name("hunter-twisted-blade-v1") / "observations.csv"
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-shared-pitch-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_chord as parent
from run_chord import digest, load, require


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False, default=str) + "\n").encode()


def claim(path, value):
    with path.open("xb") as out:
        out.write(encode(value))


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    pin = plan["shared_pitch_verification_sha256"]
    require(pin == digest(RECEIPT) and receipt["gitless"] and receipt["byte_identical_replays"] == 2
            and receipt["status"] == "PASS" and all(a["status"] == "PASS" for a in receipt["independent_audits"]),
            "accepted shared-pitch replay and audits")
    source = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in source.items():
        src = OWNER / path
        require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want, "confined pinned sources")
    closure_plan, shape, previous, method = parent.bind()
    require(load(parent.FREEZE) == method and Q(shape["speed_halfwidth_rpm"]) == Q(plan["speed_width_rpm"])
            and Q(shape["frequency_halfwidth_Hz"]) == Q(plan["frequency_width_Hz"]) and all(
                Q(closure_plan["sin_lower"][k]) <= Q(plan["sin_lower"][k]) < Q(plan["sin_upper"][k])
                <= Q(shape["sin_upper"][k]) for k in ("20", "40")),
            "same registered speed, frequency and trigonometric bounds")
    rounded = load(PARENT / "results/study.json")
    require(rounded["exact"] and rounded["speed_window_minimum_Hz_squared"][0] == rounded["speed_window_minimum_Hz_squared"][1],
            "exact inherited first-mode lower bound")
    names = ("README.md", "protocol.json", "sparse.py", "run_joint_angle.py", "audit_joint_angle.py")
    freeze = {"study": plan["study"], "source_sha256": source,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, closure_plan, previous, rounded, freeze


def observations():
    measured, computed = [], {}
    with SOURCE.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["observed_Hz"]:
                measured.append((int(row["pitch_deg"]), int(row["mode"]), int(row["rpm"]), Q(row["observed_Hz"])))
            else:
                require(row["rpm"] == "0" and row["pitch_deg"] == "", "computed stationary record")
                computed[row["mode"]] = Q(row["hunter_Hz"])
    return measured, computed


def model(plan, readings, speeds, corrections, sine):
    offset = plan["squared_frequency_objective_offset"]
    pitch = plan["pitch_deg"]
    keys = [(p, m, rpm) for rpm in speeds for p in (pitch if rpm else [None]) for m in (1, 2)]
    indexes = {key: i for i, key in enumerate(keys, 1)}
    squared = {r: Q(r, 60)**2 for r in speeds}
    rows = []

    def index(p, m, r):
        return indexes[p if r else None, m, r]

    def add(name, terms, bound=0):
        row = {}
        for i, coefficient in terms:
            row[i] = row.get(i, 0) + coefficient
        rows.append((name, {i: w for i, w in row.items() if w}, Q(bound)))

    add("allowance", [(0, 1)], offset)
    add("order/zero", [(index(None, 1, 0), 1), (index(None, 2, 0), -1)])
    for p in pitch:
        for r in speeds[1:]:
            add(f"order/{p}/{r}", [(index(p, 1, r), 1), (index(p, 2, r), -1)])
        for a, b in zip(speeds, speeds[1:]):
            for m in (1, 2):
                add(f"slope/{p}/{m}/{a}/{b}", [(index(p, m, a), 1), (index(p, m, b), -1)], squared[b] - squared[a])
        for a, b, c in zip(speeds, speeds[1:], speeds[2:]):
            left, right = squared[b] - squared[a], squared[c] - squared[b]
            first = [(index(p, 1, a), right), (index(p, 1, b), -left-right), (index(p, 1, c), left)]
            second = [(index(p, 2, a), right), (index(p, 2, b), -left-right), (index(p, 2, c), left)]
            add(f"concavity/{p}/1/{b}", first)
            add(f"concavity/{p}/2/{b}", first + second)
    d = Q(plan["frequency_width_Hz"])
    for p, m, rpm, f in readings:
        r = corrections.get((p, m, rpm), rpm)
        key = f"{p}/{m}/{rpm}"
        add(f"frequency_lower/{key}", [(0, 1), (index(p, m, r), -1)], offset - (f-d)**2)
        add(f"frequency_upper/{key}", [(0, 1), (index(p, m, r), 1)], offset + (f+d)**2)
    for r in speeds[1:]:
        s = squared[r]
        for a, b in combinations(pitch, 2):
            margin = s * sine[b-a]
            for m in (1, 2):
                add(f"angle/{a}/{b}/{m}/{r}", [(index(a, m, r), 1), (index(b, m, r), -1)], margin)
                add(f"angle/{b}/{a}/{m}/{r}", [(index(b, m, r), 1), (index(a, m, r), -1)], margin)
        first = [(index(p, 1, r), w) for p, w in zip(pitch, (1, -2, 1), strict=True)]
        second = [(index(p, 2, r), w) for p, w in zip(pitch, (1, -2, 1), strict=True)]
        centered = 2 * s * sine[20]**2
        add(f"midpoint/1/{r}", first, centered)
        add(f"midpoint/2/{r}", first + second, 2 * centered)
    return indexes, rows


def fit(plan, measured, corrections, sin_key, project):
    speeds = sorted({Q(0), *(corrections.get((p, m, r), Q(r)) for p, m, r, _ in measured)})
    sine = {int(k): Q(v) for k, v in plan[sin_key].items()}
    indexes, constraints = model(plan, measured, speeds, corrections, sine)
    lp = Tableau(constraints, len(indexes) + 1)
    primary = lp.objective({0: 1})
    lp.optimize(primary)
    main = lp.certificate(constraints, primary)
    optimum = main["primal"][0]
    members = {}
    if project:
        for mode in (1, 2):
            col = indexes[None, mode, 0]
            for label, direction in (("minimum", -1), ("maximum", 1)):
                objective = lp.objective({col: direction})
                lp.optimize(objective, primary)
                cert = lp.certificate(constraints, objective, primary)
                require(cert["primal"][0] == optimum, "same minimum allowance on the stationary face")
                members[f"{mode}/{label}"] = cert | {"stationary_Hz_squared": cert["primal"][col]}
    return {"knots_rpm": speeds, "shape_inequalities": len(constraints), "minimum_certificate": main,
            "extra_Hz_squared": Q(plan["squared_frequency_objective_offset"]) - optimum, "stationary_endpoints": members}


def five_reading_bound(plan, measured, moved):
    keys = list(map(tuple, plan["active_readings"]))
    original = {(p, m, r): f for p, m, r, f in measured}
    a, u, b, c, d = [Q(moved.get(key, key[2]), 60)**2 for key in keys]
    da = Q(plan["frequency_width_Hz"])
    al, uu, bu, cl, dl = [(original[k] + sign*da)**2 for k, sign in zip(keys, (-1, 1, 1, -1, -1), strict=True)]
    w = (b-a)/(c-a)
    k = w*(c-b)/(d-b)
    upper_sine = Q(plan["sin_upper"]["20"])
    return ((1-w)*(al-a*upper_sine) + w*cl - bu - k*(d/u*uu-dl)) / (2+k*(d/u+1))


def build(plan, _closure, previous, rounded, marker):
    measured, computed = observations()
    require(len(measured) == plan["reported_measured_rows"] and set(computed) == {"1", "2"}, "complete Table 2 roster")
    width = Q(plan["speed_width_rpm"])
    moved = {tuple(key): key[2] + sign*width for key, sign in zip(plan["active_readings"], plan["speed_corner_signs"], strict=True)}
    arms = {"printed_outer": fit(plan, measured, {}, "sin_upper", True),
            "printed_inner": fit(plan, measured, {}, "sin_lower", True),
            "shifted_inner": fit(plan, measured, moved, "sin_lower", False)}
    old = Q(previous["fits"]["coupled_printed"]["extra_Hz_squared"])
    lower = max(Q(rounded["speed_window_minimum_Hz_squared"][0]), five_reading_bound(plan, measured, moved))
    printed = [arms["printed_outer"]["extra_Hz_squared"], arms["printed_inner"]["extra_Hz_squared"]]
    varied = [lower, min(printed[1], arms["shifted_inner"]["extra_Hz_squared"])]
    require(old <= printed[0] <= printed[1] and varied[0] <= varied[1], "ordered shape and speed bounds")
    outer = arms["printed_outer"]["stationary_endpoints"]
    width_e = printed[1]-printed[0]
    stationary = {}
    for mode in (1, 2):
        lo, hi = [outer[f"{mode}/{tag}"] for tag in ("minimum", "maximum")]
        stationary[str(mode)] = [max(0, lo["stationary_Hz_squared"]-lo["primary_multiplier"]*width_e),
                                 hi["stationary_Hz_squared"]+hi["primary_multiplier"]*width_e]
    first_max = outer["1/maximum"]
    require(first_max["primary_multiplier"] > 0, "positive allowance sensitivity for the stationary first mode")
    need_extra = printed[0] + (computed["1"]**2-first_max["stationary_Hz_squared"])/first_max["primary_multiplier"]
    return marker | {"measured_rows": len(measured), "computed_stationary_Hz": computed,
                     "inherited_printed_first_mode_minimum_Hz_squared": old,
                     "printed_minimum_Hz_squared": printed, "rounded_minimum_Hz_squared": varied,
                     "printed_stationary_optimum_outer_Hz_squared": stationary,
                     "printed_allowance_lower_bound_with_computed_first_stationary_Hz_squared": need_extra,
                     "arms": arms}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh Hunter joint-pitch study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(load(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned Hunter joint-pitch method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    require(load(first) == marker and digest(study) == args.study_sha256, "pinned Hunter joint-pitch result")
    if args.action == "replay":
        require(encode(build(*inputs, marker)) == study.read_bytes(), "byte-identical Hunter joint-pitch replay")
        print(args.study_sha256)
    else:
        from audit_joint_angle import audit
        proof = audit(*inputs, load(study), marker)
        sys.stdout.buffer.write(encode(proof | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
