"""Reproduce the Hunter relative gains with exact fractional-speed rows."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-relative-gain-v1")
FAILURE = OWNER / "docs/results/2026/12-03/hunter-relative-gain-v1-audit-failure.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_gain as parent
from run_gain import claim, digest, encode, load, require, shapes


def bind():
    plan = load(HERE / "protocol.json")
    old, common, groups, shared, previous = parent.bind()
    before = parent.OUT / "study.json"
    first = parent.OUT / "first-attempt.json"
    pin = plan["parent_freeze_sha256"]
    before_pin = plan["parent_study_sha256"]
    failure_pin = plan["parent_audit_failure_sha256"]
    require(load(parent.FREEZE) == previous and digest(parent.FREEZE) == pin
            and digest(before) == before_pin and load(first)["freeze_sha256"] == pin,
            "same frozen first Hunter gain attempt")
    failed = load(FAILURE)
    require(digest(FAILURE) == failure_pin and failed["freeze_sha256"] == pin and failed["study_sha256"] == before_pin
            and failed["status"] == "FAILED_INDEPENDENT_ANGULAR_CHECK", "retained first audit failure")
    paths = previous["source_sha256"] | {str((PARENT / p).relative_to(OWNER)): v
                                         for p, v in previous["files_sha256"].items()}
    for path, want in ((parent.FREEZE, pin), (before, before_pin), (first, digest(first)), (FAILURE, failure_pin)):
        paths[str(path.relative_to(OWNER))] = want
    names = ("README.md", "protocol.json", "run_correction.py")
    method = {"study": plan["study"], "source_sha256": paths,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return old, common, groups, shared, load(before), method


def fit_at(plan, common, groups, shared, arm, certificate):
    h = Q(arm["independent_speed_halfwidth_rpm"])
    b = certificate["common_speed_correction_rpm"]
    t = certificate["common_frequency_correction_Hz"]
    raw = certificate["minimum_angle_40_multiplier"]
    gamma = raw / Q(shared["sin_upper"]["40"])
    angular40 = raw / Q(plan["sin_lower"]["40"])
    strict = shared | {"sin_upper": plan["sin_lower"]}
    measured, trace = parent.placements(plan, common, groups, h, b, t)
    speeds, indexes, base, size = shapes.constraints(strict, measured, "coupled_printed")
    rows = []
    for tag, coeff, limit in base:
        if tag.startswith(("angle/0/40/", "angle/40/0/")):
            rhs = angular40 * limit
        elif tag.startswith(("angle/", "mid_pitch/", "slope/")):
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


def build(plan, common, groups, shared, before, marker):
    cases = {}
    for name, arm in plan["arms"].items():
        old = before["arms"][name]
        certificate = parent.certify(plan, common, groups, arm)
        require(encode(certificate) == encode(old["certificate"]), "same lower bound as the first attempt")
        witness = fit_at(plan, common, groups, shared, arm, certificate)
        cases[name] = old | {"witness": witness}
    return marker | {"arms": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh corrected Hunter relative-gain study")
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
        require(encode(build(*inputs, marker)) == study.read_bytes(), "byte-identical corrected relative-gain replay")
        print(digest(study))
    else:
        from audit_gain import audit
        sys.stdout.buffer.write(encode(audit(*inputs[:-1], load(study), marker) | {"study_sha256": digest(study)}))


if __name__ == "__main__":
    main()
