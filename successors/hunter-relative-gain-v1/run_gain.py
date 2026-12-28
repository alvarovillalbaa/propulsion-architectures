"""Certify a minimum relative gain for the Hunter shared-pitch shape."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-common-zero-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-common-zero-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path[:0] = [str(PARENT), str(HERE.with_name("hunter-shared-pitch-v1")),
                str(HERE.with_name("hunter-shared-pitch-v1.1"))]
import run_common_zero as source
import run_shared_pitch as shapes
from run_common_zero import claim, digest, encode, load, require

from bounds import certify


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    pin = plan["common_zero_receipt_sha256"]
    require(pin == digest(RECEIPT) and receipt["byte_identical_replay"] and receipt["gitless"]
            and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
            "accepted common-zero predecessor")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for name, want in paths.items():
        src = OWNER / name
        require(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,
                "confined exact input")
    common_plan, groups, shared, prev = source.bind()
    require(load(source.FREEZE) == prev and digest(source.FREEZE) == receipt["freeze_sha256"]
            and digest(source.OUT / "study.json") == receipt["study_sha256"], "same frozen common-zero study")
    names = ("README.md", "protocol.json", "bounds.py", "run_gain.py", "audit_gain.py")
    method = {"study": plan["study"], "source_sha256": paths,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, common_plan, groups, shared, method


def placements(plan, common_plan, groups, h, b, t):
    observed = {}
    trace = []
    for key, rows in groups.items():
        pitch = int(key)
        allowance = source.support(common_plan, pitch, h)
        moves = plan["witness_speed_moves_in_halfwidths"].get(key, {})
        corrected = {}
        for rpm, frequency in rows:
            speed = Q(rpm) + b + allowance.get(rpm, h * moves.get(str(rpm), 0))
            require(speed not in corrected, "distinct corrected speeds within each pitch")
            corrected[speed] = frequency + t
            trace.append({"pitch_deg": pitch, "printed_rpm": rpm, "corrected_rpm": speed})
        observed[pitch] = corrected
    return observed, trace


def fit_at(plan, common_plan, groups, shared, arm, certificate):
    h = Q(arm["independent_speed_halfwidth_rpm"])
    b = certificate["common_speed_correction_rpm"]
    t = certificate["common_frequency_correction_Hz"]
    raw = certificate["minimum_angle_40_multiplier"]
    upper_sine = Q(shared["sin_upper"]["40"])
    gamma = raw / upper_sine
    strict = shared | {"sin_upper": plan["sin_lower"]}
    measured, trace = placements(plan, common_plan, groups, h, b, t)
    speeds, indexes, base, size = shapes.constraints(strict, measured, "coupled_printed")
    rows = []
    for tag, coeff, limit in base:
        fields = tag.split("/")
        if fields[0] == "angle" and abs(int(fields[1]) - int(fields[2])) == 40:
            rhs = Q(fields[3])**2 / 3600 * raw
        elif fields[0] in ("angle", "mid_pitch", "slope"):
            rhs = gamma * limit
        else:
            rhs = limit
        rows.append((tag, coeff, rhs))
    solution, _, pivots = shapes.maximize_first(rows, size)
    excess = Q(shared["objective_offset_Hz_squared"]) - solution[0]
    return {"status": "attained" if excess == 0 else "unresolved", "extra_Hz_squared": excess,
            "placements": trace, "knots_rpm": speeds,
            "ordinates_Hz_squared": {str(angle): [solution[columns[rpm]] for rpm in speeds]
                                       for angle, columns in indexes.items()},
            "inequalities": len(rows), "pivots": pivots}


def build(plan, common_plan, groups, shared, marker):
    cases = {}
    for name, arm in plan["arms"].items():
        certificate = certify(plan, common_plan, groups, arm)
        witness = fit_at(plan, common_plan, groups, shared, arm, certificate)
        raw = certificate["minimum_angle_40_multiplier"]
        brackets = [raw / Q(s) for s in (shared["sin_upper"]["40"], plan["sin_lower"]["40"])]
        cases[name] = {"certificate": certificate, "witness": witness,
                       "minimum_square_gain_ratio_interval": brackets}
    return marker | {"arms": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh Hunter relative-gain study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method,
            "pinned Hunter relative-gain method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    require(load(first) == marker and digest(study) == args.study_sha256, "pinned Hunter relative-gain outcome")
    if args.action == "replay":
        require(encode(build(*inputs, marker)) == study.read_bytes(), "byte-identical relative-gain replay")
        print(digest(study))
    else:
        from audit_gain import audit
        sys.stdout.buffer.write(encode(audit(*inputs, load(study), marker) | {"study_sha256": digest(study)}))


if __name__ == "__main__":
    main()
