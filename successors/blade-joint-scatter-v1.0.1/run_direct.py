"""Evaluate the frozen search with a directly integrated residual family."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys

from algebra import at_spring, build

HERE = Path(__file__).resolve().parent
OLDER = HERE.with_name("blade-joint-scatter-v1")
sys.path.insert(0, str(OLDER))
import run_joint as original
from run_joint import claim, digest, encode, need, polynomial_product, read, shared
from audit_joint import audit

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "algebra.py", "run_direct.py", "tests/test_direct.py")
FORMS = shared.parent.forms
BEAM = shared.parent.beam


class InheritedFamilies:
    def __init__(self, case):
        self.case = case
        self.families = {}

    def family(self, group, name):
        key = tuple(group["rpm"]), name
        if key not in self.families:
            trial = group["trials"][name]
            self.families[key] = build(self.case.models[name]["cells"], Q(trial["theta"]),
                                       list(map(Q, trial["g"])), BEAM, polynomial_product)
        return self.families[key]


class DirectStudy(original.JointStudy):
    def __init__(self, plan, case):
        super().__init__(plan, case)
        self.reused = InheritedFamilies(case)
        self.reference_bound = lru_cache(maxsize=512)(self.beta)
        self.speed_limits = lru_cache(maxsize=512)(case.speeds)

    def margin(self, family, pair, box, scales, springs, reverse=False):
        a, p, b, q = box
        if reverse:
            family, pair, scales, springs = (part[::-1] for part in (family, pair, scales, springs))
        reference = a * scales[1]
        beta = self.reference_bound(pair[1], reference, springs[1])
        speeds = tuple(dict.fromkeys(self.speed_limits(p, q)))
        bounds = []
        low, high = family
        for common in dict.fromkeys((a, b)):
            slow, fast = (common * rigidity for rigidity in scales)
            slow_elastic = slow * low.bending + springs[0] * low.theta**2
            high_forms = at_spring(high, springs[1] / fast, BEAM.value)
            for k in speeds:
                lower = (slow_elastic + k * low.geometric) / low.mass
                upper = fast * shared.parent.ritz(high_forms, k / fast)
                denominator = high.mass**3 * (1 - beta * upper)
                if denominator <= 0:
                    return None
                correction = fast**2 * BEAM.value(high_forms["numerator"], k / fast) / (reference * denominator)
                bounds.append(upper - lower - correction)
        return min(bounds)

    def fresh(self, pair, scales, springs, lot, speed):
        c = self.case
        speed_term = sum(self.speed_limits(speed, speed)) / 2
        families = []
        for name, factor, spring in zip(pair, scales, springs, strict=True):
            rigidity = lot * factor
            theta, g = shared.parent.trial(c.steady, c.spectral, c.polys, c.operators[name],
                                          spring / rigidity, speed_term / rigidity)
            families.append(build(c.models[name]["cells"], theta, g, BEAM, polynomial_product))
        return families


def bind():
    plan = read(HERE / "protocol.json")
    bound, inherited = original.bind()
    original.admit(inherited, plan["parent_freeze_sha256"])
    freeze = {"study": plan["study"], "parent_freeze_sha256": plan["parent_freeze_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return bound, freeze


def admit(freeze, pin):
    need(pin == digest(FREEZE) and read(FREEZE) == freeze, "externally pinned direct evaluation")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def part(bound, index, marker):
    plan, inputs, prior = bound
    case = shared.spring_cases(inputs)[index]
    previous = prior["rows"][index]
    solver = DirectStudy(plan, case)
    result = {"alpha": case.alpha, "nominal_root_stiffness_N_m_per_rad": Q(previous["root_stiffness_N_m_per_rad"]),
              "prior_material_only_order_ppm": previous["ordered_units"],
              "rows": [solver.solve(units) for units in plan["differential_rigidity_ppm"]]}
    return marker | {"index": index, "result": result}


def assemble(bound, marker):
    plan, _, previous = bound
    parts = []
    for i, prior in enumerate(previous["rows"]):
        entry = read(OUT / f"spring-{i}.json")
        need(all(entry[k] == v for k, v in marker.items()) and entry["index"] == i
             and entry["result"]["alpha"] == prior["alpha"], "same captured spring and method")
        parts.append(entry["result"])
    return marker | {"fraction_scale": plan["fraction_scale"], "springs": parts}


def controls(bound):
    _, inputs, _ = bound
    checks = 0
    for case in shared.spring_cases(inputs):
        for group in (case.case["points"][0], case.bands[len(case.bands) // 2]):
            for name, trial in group["trials"].items():
                cells = case.models[name]["cells"]
                theta, g = Q(trial["theta"]), list(map(Q, trial["g"]))
                direct = build(cells, theta, g, BEAM, polynomial_product)
                inherited = shared.trial_family(cells, trial, case.alpha, FORMS, polynomial_product)
                for effective in (case.alpha/2, case.alpha, case.alpha*Q(9, 11), case.alpha*4, case.alpha*Q(101, 97)):
                    got = at_spring(direct, effective, BEAM.value)
                    expected = FORMS(cells, theta, g, effective, polynomial_product)
                    need(got == shared.at_spring(inherited, effective) == {"theta": theta, "g": g} | expected,
                         "identical residual, mass and stiffness at every controlled trial")
                    checks += 1
    return {"status": "PASS", "exact_form_comparisons": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "begin", "spring", "replay-spring", "assemble", "controls", "audit", "compare"))
    parser.add_argument("--index", type=int, choices=range(5))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    parser.add_argument("--parent-study-sha256")
    args = parser.parse_args()
    bound, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    first = OUT / "first-attempt.json"
    if args.action == "begin":
        OUT.mkdir()
        claim(first, marker)
        return
    need(read(first) == marker, "recorded exclusive capture")
    if args.action == "controls":
        sys.stdout.buffer.write(encode(controls(bound)))
        return
    if args.action in ("spring", "replay-spring"):
        need(args.index is not None, "choose one registered spring index")
        dest = OUT / f"spring-{args.index}.json"
        if args.action == "spring":
            need(not dest.exists(), "fresh spring output")
            claim(dest, part(bound, args.index, marker))
        else:
            need(args.study_sha256 == digest(dest) and dest.read_bytes() == encode(part(bound, args.index, marker)),
                 "externally pinned byte-identical spring replay")
        print(digest(dest))
        return
    study = OUT / "study.json"
    if args.action == "assemble":
        claim(study, assemble(bound, marker))
        print(digest(study))
        return
    need(digest(study) == args.study_sha256 and study.read_bytes() == encode(assemble(bound, marker)),
         "externally pinned assembled capture")
    saved = read(study)
    if args.action == "audit":
        sys.stdout.buffer.write(encode(audit(bound, marker, saved) | {"study_sha256": args.study_sha256}))
    else:
        _, original_method = original.bind()
        inherited = original.admit(original_method, freeze["parent_freeze_sha256"])
        parent = original.recorded(inherited, args.parent_study_sha256)
        need(saved["springs"] == parent["springs"] and saved["fraction_scale"] == parent["fraction_scale"],
             "every inherited numerical result and search choice agrees")
        sys.stdout.buffer.write(encode({"status": "PASS", "comparisons": 15,
                                       "parent_study_sha256": args.parent_study_sha256, "direct_study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
