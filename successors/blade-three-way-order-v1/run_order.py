"""Certify simultaneous first-flap order in three inherited regimes."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
sys.path.insert(0, str(HERE.with_name("blade-order-crossings-v1")))
from run_crossings import bind as bind_crossings, direct
from run_joint import adverse, claim, digest, encode, need, read, trial_fields

FILES = ("README.md", "protocol.json", "run_order.py", "audit_order.py")
RECEIPT = OWNER / "docs/results/2026/11-28/blade-order-crossings-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["crossing_receipt_sha256"], "pinned crossing receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and
         all(digest(OWNER / p) == pin for p, pin in receipt["files_sha256"].items()),
         "unchanged crossing evidence")
    inherited, bound, roles, _ = bind_crossings()
    need(plan["roles"] == inherited["roles"] and plan["speed_domain_rpm"] == inherited["speed_domain_rpm"]
         and plan["common_rigidity_factor"] == bound[0]["common_rigidity_factor"]
         and plan["point_speed_rpm"] == plan["speed_domain_rpm"][1]
         and plan["maximum_point_joint_ppm"] == bound[0]["maximum_joint_scatter_ppm"],
         "inherited scope and scatter bounds")
    frozen = {"study": plan["study"], "crossing_receipt_sha256": plan["crossing_receipt_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, bound, roles, frozen


def signed_certificate(solver, family, pair, box, material, springs):
    for sign in (1, -1):
        gap = solver.margin(family, pair, box, material, springs, reverse=(sign == -1))
        if gap is not None and gap > 0:
            return {"sign": sign, "lower_gap": gap, "trials": trial_fields(family)}
    return {"sign": 0, "trials": trial_fields(family)}


def continuous_cover(solver, pair, common, speed, material, springs, max_depth):
    pending = [((common[0], speed[0], common[1], speed[1]), 0, None)]
    cells = []
    while pending:
        box, depth, family = pending.pop()
        a, p, b, q = box
        middle, rpm = (a + b) / 2, (p + q) / 2
        proof = {} if family is None else signed_certificate(solver, family, pair, box, material, springs)
        if not proof.get("sign"):
            family = solver.fresh(pair, material, springs, middle, rpm)
            proof = signed_certificate(solver, family, pair, box, material, springs)
        if proof["sign"] or depth == max_depth:
            cells.append({"box": box, **proof})
        else:
            halves = ((a, p, b, rpm), (a, rpm, b, q)) if depth % 2 == 0 else (
                (a, p, middle, q), (middle, p, b, q))
            pending.extend((half, depth + 1, family) for half in reversed(halves))
    return cells


def point_study(solver, profiles, common, rpm, material, inherited_joint, plan):
    box = common, rpm, common, rpm
    scale = solver.plan["fraction_scale"]
    alpha = solver.case.alpha

    def compare(pair, e, j):
        bending, spring = adverse(alpha, Q(e, scale), Q(j, scale))
        trial = solver.fresh(pair, bending, spring, common, rpm)
        return signed_certificate(solver, trial, pair, box, bending, spring)

    adjacent = list(pairwise(profiles))
    nominal = [compare(pair, 0, 0) for pair in adjacent]
    adverse_adjacent = [compare(pair, material, inherited_joint) for pair in adjacent]
    outer = profiles[0], profiles[-1]
    checks = []

    def probe(joint):
        proof = compare(outer, material, joint)
        checks.append({"joint_ppm": joint, **proof})
        return proof["sign"]

    low, high = inherited_joint, plan["maximum_point_joint_ppm"]
    low_sign, high_sign = probe(low), probe(high)
    lower = low if low_sign == 1 else None
    upper = high if high_sign == -1 else None
    if lower is not None and upper is not None:
        while upper - lower > 1:
            middle = (upper + lower) // 2
            sign = probe(middle)
            if sign == 1:
                lower = middle
            elif sign == -1:
                upper = middle
            else:
                break
    if upper is None or any(x["sign"] != -1 for x in adverse_adjacent):
        upper = None
    return {"common": common, "rpm": rpm, "nominal_adjacent": nominal, "adverse_adjacent": adverse_adjacent,
            "outer_search": checks, "excluded_through_joint_ppm": lower, "attainable_at_joint_ppm": upper}


def evaluate(plan, bound, roles, marker):
    prior, inputs, _ = bound
    cases = direct.shared.spring_cases(inputs)
    profiles = inputs[3]["profiles"]
    common, speed = tuple(map(Q, plan["common_rigidity_factor"])), tuple(map(Q, plan["speed_domain_rpm"]))
    outer = profiles[0], profiles[-1]
    result = []
    for (index, material), row in roles.items():
        case = cases[index]
        solver = direct.DirectStudy(prior, case)
        joint = row["joint_reversal_ppm"]
        scale = prior["fraction_scale"]
        bending, springs = adverse(case.alpha, Q(material, scale), Q(joint, scale))
        cells = continuous_cover(solver, outer, common, speed, bending, springs, plan["maximum_cover_depth"])
        point = point_study(solver, profiles, Q(row["reversal_witness"]["common"]), Q(plan["point_speed_rpm"]),
                            material, joint, plan)
        result.append({"spring_index": index, "material_ppm": material, "joint_ppm": joint,
                       "nominal_N_m_per_rad": case.alpha * inputs[1]["flap_rigidity_N_m2"] / inputs[1]["span_m"],
                       "outer_gap_cover": cells, "point": point})
    return marker | {"profiles": profiles, "roles": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, bound, roles, frozen = bind()
    if args.action == "seal":
        claim(FREEZE, frozen)
        print(digest(FREEZE))
        return
    pin = args.freeze_sha256
    need(digest(FREEZE) == pin and read(FREEZE) == frozen, "pinned three-way method")
    marker = {"study": plan["study"], "freeze_sha256": pin}
    attempt, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        claim(attempt, marker)
        claim(result, evaluate(plan, bound, roles, marker))
        print(digest(result))
        return
    need(read(attempt) == marker and digest(result) == args.study_sha256, "pinned three-way first result")
    if args.action == "replay":
        need(encode(evaluate(plan, bound, roles, marker)) == result.read_bytes(), "byte-identical three-way replay")
        print(args.study_sha256)
    else:
        from audit_order import audit
        report = audit(plan, bound, roles, read(result), marker)
        sys.stdout.buffer.write(encode(report | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
