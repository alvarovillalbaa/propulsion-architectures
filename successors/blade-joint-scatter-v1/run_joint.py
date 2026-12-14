"""Enclose allowable differential joint stiffness in the rotating beam model."""

import argparse
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-shared-rigidity-v1")
sys.path.insert(0, str(PARENT))
import run_shared as shared
from run_shared import at_spring, claim, corner_gap, digest, encode, need, polynomial_product, read, trial_family, trial_fields

RECEIPT = OWNER / "docs/results/2026/11-28/blade-shared-rigidity-verification.json"
METHOD = ("README.md", "protocol.json", "run_joint.py", "audit_joint.py", "tests/test_joint.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned shared rigidity evidence")
    evidence = read(RECEIPT)
    need(evidence["status"] == "PASS" and all(digest(OWNER / k) == v for k, v in evidence["files_sha256"].items()),
         "unchanged shared rigidity result and method")
    (prior, inputs, _), previous_freeze = shared.bind()
    previous = shared.recorded(shared.admit(previous_freeze, evidence["freeze_sha256"]), evidence["study_sha256"])
    need(all(plan[k] == prior[k] for k in ("common_rigidity_factor", "speed_range_rpm", "spring_alpha", "fraction_scale"))
         and plan["differential_rigidity_ppm"] == [0, 1000, 2000]
         and 0 < plan["initial_cover_offset_ppm"] <= plan["maximum_joint_scatter_ppm"] < plan["fraction_scale"]
         and plan["maximum_rectangle_depth"] >= 0, "registered rigidity and stiffness ranges")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": evidence["study_sha256"], "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return (plan, inputs, previous), freeze


def adverse(alpha, bending, spring):
    return (1 + bending, 1 - bending), (alpha * (1 + spring), alpha * (1 - spring))


class JointStudy:
    def __init__(self, plan, case):
        self.plan, self.case = plan, case
        self.low, self.high = map(Q, plan["common_rigidity_factor"])
        self.reused = shared.LotCase(plan, case)

    def beta(self, name, rigidity, stiffness):
        c = self.case
        trial = c.case["stationary"][name]["trial"]
        root = stiffness / rigidity
        bending = Q(trial["elastic"]) - c.alpha * Q(trial["theta"])**2
        value = bending + root * Q(trial["theta"])**2
        moments = c.moments[name]
        bound = min(moments[3] / 3, moments[3] / 3 + moments[2] / root - Q(trial["mass"]) / value)
        need(bound > 0, "positive stationary reference second inverse bound")
        return bound / rigidity

    def margin(self, family, pair, box, scales, springs, reverse=False):
        a, p, b, q = box
        if reverse:
            family, pair, scales, springs = (part[::-1] for part in (family, pair, scales, springs))
        reference = a * scales[1]
        beta = self.beta(pair[1], reference, springs[1])
        speeds = self.case.speeds(p, q)
        bounds = []
        for lot in dict.fromkeys((a, b)):
            sa, sb = (lot * factor for factor in scales)
            slow, fast = (at_spring(trial, spring / rigid) for trial, spring, rigid in zip(family, springs, (sa, sb), strict=True))
            bounds.extend(corner_gap(slow, fast, sa, sb, reference, k, beta) for k in dict.fromkeys(speeds))
        return None if None in bounds else min(bounds)

    def fresh(self, pair, scales, springs, lot, speed):
        c = self.case
        speed_term = sum(c.speeds(speed, speed)) / 2
        families = []
        for name, factor, spring in zip(pair, scales, springs, strict=True):
            rigidity = lot * factor
            effective = spring / rigidity
            theta, g = shared.parent.trial(c.steady, c.spectral, c.polys, c.operators[name], effective, speed_term / rigidity)
            cells = c.models[name]["cells"]
            computed = shared.parent.forms(cells, theta, g, effective, polynomial_product)
            families.append(trial_family(cells, {"theta": theta, "g": g} | computed, effective,
                                         shared.parent.forms, polynomial_product))
        return families

    def witness(self, family, pair, scales, springs, lot, speed):
        gap = self.margin(family, pair, (lot, speed, lot, speed), scales, springs, reverse=True)
        if gap is not None and gap > 0:
            return {"pair": pair, "common": lot, "rpm": speed, "lower_gap": gap, "trials": trial_fields(family)}
        return None

    def point(self, scales, springs):
        c = self.case
        stationary = next(row for row in c.case["points"] if Q(row["rpm"][0]) == 0)
        for pair in c.pairs:
            family = [self.reused.family(stationary, name) for name in pair]
            for lot in (self.high, self.low, Q(1)):
                proof = self.witness(family, pair, scales, springs, lot, Q(0))
                if proof:
                    return proof
                forward = self.margin(family, pair, (lot, Q(0), lot, Q(0)), scales, springs)
                if forward is None or forward <= 0:
                    refitted = self.fresh(pair, scales, springs, lot, Q(0))
                    proof = self.witness(refitted, pair, scales, springs, lot, Q(0))
                    if proof:
                        return proof
        return None

    def cover(self, scales, springs):
        cover = []
        for pair in self.case.pairs:
            for band in self.case.bands:
                left, right = map(Q, band["rpm"])
                pending = [(self.low, left, self.high, right, 0)]
                inherited = [self.reused.family(band, name) for name in pair]
                while pending:
                    a, p, b, q, depth = pending.pop()
                    box = a, p, b, q
                    mid_lot, mid_speed = (a + b) / 2, (p + q) / 2
                    family = inherited
                    gap = self.margin(family, pair, box, scales, springs)
                    if gap is None or gap <= 0:
                        family = self.fresh(pair, scales, springs, mid_lot, mid_speed)
                        gap = self.margin(family, pair, box, scales, springs)
                    if gap is not None and gap > 0:
                        cover.append({"pair": pair, "common": [a, b], "rpm": [p, q], "lower_gap": gap,
                                      "trials": trial_fields(family)})
                        continue
                    for lot, rpm in product((a, b), (p, q)):
                        result = self.witness(family, pair, scales, springs, lot, rpm)
                        if result:
                            return "reversed", result
                    if depth == self.plan["maximum_rectangle_depth"]:
                        return "unresolved", {"pair": pair, "common": [a, b], "rpm": [p, q], "lower_gap": gap}
                    if (b - a) * (right - left) >= (q - p) * (self.high - self.low):
                        pending.extend(((mid_lot, p, b, q, depth + 1), (a, p, mid_lot, q, depth + 1)))
                    else:
                        pending.extend(((a, mid_speed, b, q, depth + 1), (a, p, b, mid_speed, depth + 1)))
        return "ordered", cover

    def solve(self, rigidity_units):
        denominator = self.plan["fraction_scale"]
        bending = Q(rigidity_units, denominator)
        ceiling = self.plan["maximum_joint_scatter_ppm"]
        search = []

        def parameters(units):
            return adverse(self.case.alpha, bending, Q(units, denominator))

        witness = self.point(*parameters(ceiling))
        search.append([ceiling, "stationary_reversal" if witness else "no_stationary_witness"])
        hi = ceiling if witness else None
        if witness:
            lo = 0
            while hi - lo > 1:
                mid = (hi + lo) // 2
                reversed_point = self.point(*parameters(mid))
                search.append([mid, "stationary_reversal" if reversed_point else "no_stationary_witness"])
                if reversed_point:
                    hi, witness = mid, reversed_point
                else:
                    lo = mid
        offset = self.plan["initial_cover_offset_ppm"] if hi is not None else 0
        failures = []
        while True:
            lo = max(0, (ceiling if hi is None else hi) - offset)
            state, proof = self.cover(*parameters(lo))
            search.append([lo, state])
            if state == "ordered":
                break
            if state == "reversed":
                hi, witness = lo, proof
            else:
                failures.append({"units": lo, **proof})
            if lo == 0:
                lo, proof = None, []
                break
            offset = max(self.plan["initial_cover_offset_ppm"], 2 * offset)
        return {"rigidity_ppm": rigidity_units, "joint_ordered_ppm": lo, "joint_reversal_ppm": hi,
                "ordered_cover": proof, "reversal_witness": witness, "unresolved": failures, "search": search}


def evaluate(bound, marker):
    plan, inputs, previous = bound
    rows = []
    for case, prior in zip(shared.spring_cases(inputs), previous["rows"], strict=True):
        joint = JointStudy(plan, case)
        rows.append({"alpha": case.alpha, "nominal_root_stiffness_N_m_per_rad": Q(prior["root_stiffness_N_m_per_rad"]),
                     "prior_material_only_order_ppm": prior["ordered_units"],
                     "rows": [joint.solve(k) for k in plan["differential_rigidity_ppm"]]})
    return marker | {"fraction_scale": plan["fraction_scale"], "springs": rows}


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned joint-scatter method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned first joint-scatter result")
    return read(path)


def args(actions=False):
    parser = argparse.ArgumentParser(description=__doc__)
    if actions:
        parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256", required=not actions)
    parser.add_argument("--study-sha256", required=not actions)
    return parser.parse_args()


def main():
    options = args(actions=True)
    bound, freeze = bind()
    if options.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, options.freeze_sha256)
    path = OUT / "study.json"
    if options.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(path, evaluate(bound, marker))
    else:
        need(encode(recorded(marker, options.study_sha256)) == encode(evaluate(bound, marker)), "byte-identical joint-scatter replay")
    print(digest(path))


if __name__ == "__main__":
    main()
