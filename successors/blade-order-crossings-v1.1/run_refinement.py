"""Refine the archived crossing cover using closer spectral secants."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("blade-order-crossings-v1")))
import run_crossings as parent
from run_crossings import FixedPath, direct, slope_bounds
from run_joint import adverse, claim, digest, encode, need, read

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_refinement.py", "audit_refinement.py")


def bind():
    plan = read(HERE / "protocol.json")
    _, bound, _, freeze = parent.bind()
    need(read(parent.FREEZE) == freeze and digest(parent.FREEZE) == plan["parent_freeze_sha256"],
         "pinned source method")
    source = parent.OUT / "study.json"
    need(digest(source) == plan["parent_study_sha256"], "pinned crossing partition")
    saved = read(source)
    need(len(saved["paths"]) == 6 and all(len(p["crossing_groups"]) == 1 for p in saved["paths"]),
         "six single-interval paths in the archived cover")
    return plan, bound, saved, {"study": plan["study"], "files_sha256": {name: digest(HERE / name) for name in FILES}}


def gap_sign(sample):
    slow, fast = sample["eigenvalues"]
    if fast[0] > slow[1]:
        return 1
    if fast[1] < slow[0]:
        return -1
    return 0


def refine(path, source, plan):
    lo, hi = map(Q, source["rpm"])
    need(source["endpoint_signs"] == [1, -1], "positive-to-negative source bracket")
    uniqueness = source["classification"] == "unique"
    attempts, probes = [], []
    if not uniqueness:
        a, b = (path.spectral_point(speed) for speed in (lo, hi))
        for offset in plan["slope_offsets_rpm"]:
            before, after = (path.spectral_point(speed) for speed in (lo - offset, hi + offset))
            bounds = slope_bounds(before, a, b, after)
            attempts.append({"offset_rpm": offset, "points": [before, a, b, after], "gap_slope": bounds})
            if bounds[1] < 0:
                uniqueness = True
                break
    if uniqueness:
        while hi - lo > Q(plan["target_width_rpm"]):
            for part in map(Q, plan["probe_fractions"]):
                sample = path.spectral_point(lo + part * (hi - lo))
                sign = gap_sign(sample)
                probes.append(sample | {"sign": sign})
                if sign > 0:
                    lo = sample["rpm"]
                    break
                if sign < 0:
                    hi = sample["rpm"]
                    break
            else:
                break
    return {"initial_rpm": source["rpm"], "final_rpm": [lo, hi], "unique": uniqueness,
            "new_secants": attempts, "point_probes": probes}


def evaluate(plan, bound, saved, marker):
    old, inputs, _ = bound
    cases = direct.shared.spring_cases(inputs)
    paths = []
    for source in saved["paths"]:
        case = cases[source["spring_index"]]
        scales, springs = adverse(case.alpha, Q(source["material_ppm"], old["fraction_scale"]),
                                  Q(source["joint_ppm"], old["fraction_scale"]))
        identity = {k: source[k] for k in ("spring_index", "material_ppm", "joint_ppm", "pair", "common", "nominal_N_m_per_rad")}
        path = FixedPath(direct.DirectStudy(old, case), tuple(source["pair"]), Q(source["common"]), scales, springs)
        paths.append(identity | refine(path, source["crossing_groups"][0], plan))
    return marker | {"parent_study_sha256": plan["parent_study_sha256"], "paths": paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, bound, saved, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    pin = args.freeze_sha256
    need(read(FREEZE) == freeze and digest(FREEZE) == pin, "pinned refinement protocol")
    marker = {"study": plan["study"], "freeze_sha256": pin}
    path = OUT / "study.json"
    if args.action == "capture":
        claim(OUT / "first-attempt.json", marker)
        claim(path, evaluate(plan, bound, saved, marker))
        print(digest(path))
        return
    need(read(OUT / "first-attempt.json") == marker and digest(path) == args.study_sha256, "pinned refinement capture")
    if args.action == "replay":
        need(encode(evaluate(plan, bound, saved, marker)) == path.read_bytes(), "byte-identical replay")
        print(args.study_sha256)
    else:
        from audit_refinement import audit
        result = audit(plan, bound, saved, read(path), marker)
        sys.stdout.buffer.write(encode(result | {"freeze_sha256": pin, "study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
