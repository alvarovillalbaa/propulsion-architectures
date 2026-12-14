"""Fit the first Hunter mode with shared-pitch spectral restrictions."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = OWNER / "successors/hunter-twisted-blade-v1/observations.csv"
LINEAR = OWNER / "successors/hunter-joint-mode-curvature-v1/linear.py"
PRIOR = OWNER / "successors/hunter-joint-speed-window-v1"
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-joint-speed-window-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
ARMS = ("independent", "stationary_only", "coupled_printed", "coupled_rounded_outer")

sys.path.insert(0, str(LINEAR.parent))
sys.path.insert(0, str(SOURCE.parent))
from linear import maximize_first
from run import claim, digest, encode, load, require


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["speed_window_receipt_sha256"]
    require(pin == digest(RECEIPT), "pinned speed-window receipt")
    receipt = load(RECEIPT)
    require(receipt["exact_replay"] and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
            "verified earlier reading windows")
    inherited = {}
    for path in (SOURCE, LINEAR, SOURCE.parent / "run.py", PRIOR / "freeze.json", PRIOR / "results/study.json"):
        key = str(path.relative_to(OWNER))
        value = receipt["files_sha256"][key]
        require(path.resolve() == path and digest(path) == value, "confined verified reading and method")
        inherited[key] = value
    require(digest(PRIOR / "results/study.json") == receipt["study_sha256"]
            and digest(PRIOR / "freeze.json") == receipt["freeze_sha256"], "same earlier windows and outcomes")
    freeze = {"study": plan["study"], "speed_window_receipt_sha256": pin,
              "inherited_files_sha256": inherited,
              "files_sha256": {name: digest(HERE / name) for name in
                              ("protocol.json", "README.md", "run_shared_pitch.py", "audit_shared_pitch.py")}}
    return plan, freeze


def read_observations(pitches):
    observations = defaultdict(dict)
    retained = []
    with SOURCE.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["observed_Hz"] and row["mode"] == "1":
                pitch, speed = int(row["pitch_deg"]), int(row["rpm"])
                require(speed not in observations[pitch], "unique first-mode speed within each pitch")
                observations[pitch][speed] = Q(row["observed_Hz"])
            else:
                retained.append([row["pitch_deg"], row["mode"], row["rpm"], row["observed_Hz"], row["hunter_Hz"]])
    require(sorted(observations) == pitches and sum(map(len, observations.values())) == 14 and len(retained) == 11,
            "complete archived 23 measured and two calculated rows")
    return observations, retained


def observe_bounds(frequency, rpm, width, allowance):
    lower, upper = (frequency-allowance)**2, (frequency+allowance)**2
    s = Q(rpm, 60)**2
    a, b = (Q(rpm-width, 60)**2, Q(rpm+width, 60)**2)
    beta = s/a
    return min(s/b*lower, lower-(s-a)), max(beta*upper, upper+(b-s)), beta


def constraints(plan, measured, arm):
    speeds = sorted({0, *(rpm for values in measured.values() for rpm in values)})
    coords = {rpm: Q(rpm, 60)**2 for rpm in speeds}
    offset = Q(plan["objective_offset_Hz_squared"])
    separate = arm == "independent"
    angular = arm in ("coupled_printed", "coupled_rounded_outer")
    width = Q(plan["speed_halfwidth_rpm"]) if arm == "coupled_rounded_outer" else Q(0)
    allowance = Q(plan["frequency_halfwidth_Hz"])
    indexes = {}
    next_column = 1 if separate else 2
    for pitch in sorted(measured):
        indexes[pitch] = {}
        for speed in speeds:
            if not separate and speed == 0:
                indexes[pitch][speed] = 1
            else:
                indexes[pitch][speed] = next_column
                next_column += 1
    rows = []

    def add(label, terms, bound=0):
        coefficients = [Q(0)]*next_column
        for index, value in terms:
            coefficients[index] += value
        rows.append((label, coefficients, bound))

    add("objective_cap", [(0, 1)], offset)
    for pitch, observed in sorted(measured.items()):
        by_speed = indexes[pitch]
        for a,b in zip(speeds, speeds[1:]):
            add(f"slope/{pitch}/{a}/{b}", [(by_speed[a], 1), (by_speed[b], -1)], coords[b]-coords[a])
        for a,b,c in zip(speeds, speeds[1:], speeds[2:]):
            left, right = coords[b]-coords[a], coords[c]-coords[b]
            add(f"concave/{pitch}/{a}/{b}/{c}", [(by_speed[a], right), (by_speed[b], -left-right), (by_speed[c], left)])
        for speed, f in sorted(observed.items()):
            lo, hi, growth = observe_bounds(f, speed, width, allowance)
            add(f"read_low/{pitch}/{speed}", [(0, 1), (by_speed[speed], -1)], offset-lo)
            add(f"read_high/{pitch}/{speed}", [(0, growth), (by_speed[speed], 1)], hi+growth*offset)
    if angular:
        sin = {int(angle): Q(value) for angle, value in plan["sin_upper"].items()}
        for rpm in speeds[1:]:
            s = coords[rpm]
            for a,b in combinations(sorted(measured), 2):
                margin = s*sin[b-a]
                add(f"angle/{a}/{b}/{rpm}", [(indexes[a][rpm], 1), (indexes[b][rpm], -1)], margin)
                add(f"angle/{b}/{a}/{rpm}", [(indexes[b][rpm], 1), (indexes[a][rpm], -1)], margin)
            add(f"mid_pitch/{rpm}", [(indexes[0][rpm], 1), (indexes[20][rpm], -2), (indexes[40][rpm], 1)],
                2*s*sin[20]**2)
    return speeds, indexes, rows, next_column


def evaluate(plan, measured, retained, marker):
    options = {}
    for arm in ARMS:
        speeds, indexes, rows, count = constraints(plan, measured, arm)
        x, dual, pivots = maximize_first(rows, count)
        options[arm] = {"extra_Hz_squared": str(Q(plan["objective_offset_Hz_squared"])-x[0]),
                        "ordinates_Hz_squared": {str(p): [str(x[by_speed[s]]) for s in speeds] for p, by_speed in indexes.items()},
                        "dual_multipliers": {label: str(v) for (label, _, _), v in zip(rows, dual, strict=True) if v},
                        "inequalities": len(rows), "pivots": pivots}
        print(f"Certified {arm}", file=sys.stderr, flush=True)
    return marker | {"speeds_rpm": speeds, "fits": options, "retained_source_rows": retained}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh shared-pitch study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned shared-pitch method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    inputs = (plan, *read_observations(plan["pitches_deg"]))
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(*inputs, marker))
        print(digest(study))
        return
    require(load(first) == marker and digest(study) == args.study_sha256, "pinned shared-pitch outcome")
    if args.action == "replay":
        require(study.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical shared-pitch replay")
        print(args.study_sha256)
    else:
        from audit_shared_pitch import audit
        sys.stdout.buffer.write(encode(audit(*inputs, load(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
