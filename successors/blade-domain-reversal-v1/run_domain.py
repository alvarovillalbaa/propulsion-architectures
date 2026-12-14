"""Bracket the reversal allowance over a common speed and rigidity rectangle."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRIOR = HERE.with_name("blade-three-way-order-v1")
sys.path.insert(0, str(PRIOR))
import run_order as parent
from run_order import adverse, claim, digest, direct, encode, need, read, trial_fields

RECEIPT = OWNER / "docs/results/2026/12-02/blade-three-way-order-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_domain.py", "audit_domain.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["three_way_receipt_sha256"], "pinned three-way receipt")
    receipt = read(RECEIPT)
    pins = receipt["files_sha256"]
    need(receipt["status"] == "PASS" and receipt["independent_audit"]["status"] == "PASS"
         and all(digest(OWNER / p) == h for p, h in pins.items()), "unchanged audited three-way evidence")
    prior, bound, roles, frozen = parent.bind()
    prefix = PRIOR.relative_to(OWNER).as_posix()
    old = read(PRIOR / "results/study.json")
    need(read(PRIOR / "freeze.json") == frozen and receipt["freeze_sha256"] == pins[f"{prefix}/freeze.json"]
         and receipt["study_sha256"] == pins[f"{prefix}/results/study.json"]
         and old["freeze_sha256"] == receipt["freeze_sha256"] and old["profiles"] == bound[1][3]["profiles"]
         and all(plan[k] == prior[k] for k in ("common_rigidity_factor", "speed_domain_rpm"))
         and plan["cases"] == prior["roles"], "same three beam cases and common domain")
    method = {"study": plan["study"], "three_way_receipt_sha256": plan["three_way_receipt_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, bound, roles, old, method


def next_query(low, high, undecided, tolerance):
    if high-low <= tolerance:
        return None
    checkpoints = [low, *sorted(j for j in undecided if low < j < high), high]
    a, b = max(pairwise(checkpoints), key=lambda ab: (ab[1]-ab[0], -ab[0]))
    return (a+b)//2 if b-a > 1 else None


class Search:
    def __init__(self, plan, solver, profiles, material):
        self.plan, self.solver, self.profiles, self.material = plan, solver, profiles, material
        self.outer = profiles[0], profiles[-1]
        self.common = tuple(map(Q, plan["common_rigidity_factor"]))
        self.speed = tuple(map(Q, plan["speed_domain_rpm"]))

    def offsets(self, joint):
        scale = self.solver.plan["fraction_scale"]
        return adverse(self.solver.case.alpha, Q(self.material, scale), Q(joint, scale))

    def fresh(self, pair, joint, point):
        bending, spring = self.offsets(joint)
        return self.solver.fresh(pair, bending, spring, *point)

    def check(self, pair, box, joint, family, reverse):
        bending, springs = self.offsets(joint)
        value = self.solver.margin(family, pair, box, bending, springs, reverse=reverse)
        if value is not None and value > 0:
            return {"lower_gap": value, "trials": trial_fields(family)}
        return None

    def reversal(self, joint, point, trial=None):
        box = (*point, *point)
        if trial is None:
            trial = self.fresh(self.outer, joint, point)
        first = self.check(self.outer, box, joint, trial, True)
        if first is None:
            return None
        comparisons = [{"pair": self.outer, "joint_ppm": joint, **first}]
        for pair in pairwise(self.profiles):
            proof = self.check(pair, box, joint, self.fresh(pair, joint, point), True)
            if proof is None:
                return None
            comparisons.append({"pair": pair, "joint_ppm": joint, **proof})
        return {"point": point, "comparisons": comparisons}

    def restore(self, inherited):
        out = []
        for cell in inherited:
            family = [direct.build(self.solver.case.models[name]["cells"], Q(body["theta"]),
                                   list(map(Q, body["g"])), direct.BEAM, direct.polynomial_product)
                      for name, body in zip(self.outer, cell["trials"], strict=True)]
            out.append((tuple(map(Q, cell["box"])), family))
        return out

    def probe(self, joint, warm, best_point):
        points = dict.fromkeys((best_point, *((c, n) for n in self.speed[::-1] for c in self.common[::-1])))
        visited = {"point_tests": 0, "cells_visited": 0}
        for point in points:
            visited["point_tests"] += 1
            witness = self.reversal(joint, point)
            if witness is not None:
                return "attainable", witness, visited, None
        pending = sorted(((box, fam, 0) for box, fam in warm), key=lambda x: (x[0][3], x[0][2], x[0][1], x[0][0]))
        proved, updated = [], []
        for _ in range(self.plan["maximum_cells_per_query"]):
            if not pending:
                break
            box, family, depth = pending.pop()
            visited["cells_visited"] += 1
            a, p, b, q = box
            middle, rpm = (a+b)/2, (p+q)/2
            proof = self.check(self.outer, box, joint, family, False)
            if proof is None:
                family = self.fresh(self.outer, joint, (middle, rpm))
                proof = self.check(self.outer, box, joint, family, False)
            if proof is not None:
                proved.append({"box": box, **proof})
                updated.append((box, family))
                continue
            visited["point_tests"] += 1
            witness = self.reversal(joint, (middle, rpm), family)
            if witness is not None:
                return "attainable", witness, visited, None
            if depth >= self.plan["maximum_additional_depth_per_tile"]:
                return "undecided", {"reason": "tile_depth", "box": box}, visited, None
            halves = ((a, p, b, rpm), (a, rpm, b, q)) if depth % 2 == 0 else (
                      (a, p, middle, q), (middle, p, b, q))
            pending.extend((half, family, depth+1) for half in halves)
        if pending:
            return "undecided", {"reason": "query_cell_budget", "next_box": pending[-1][0]}, visited, None
        return "excluded", proved, visited, updated


def evaluate(plan, bound, roles, old, marker):
    prior, inputs, _ = bound
    cases = direct.shared.spring_cases(inputs)
    profiles = old["profiles"]
    rows = []
    for (index, material), span in zip(roles, old["roles"], strict=True):
        case = cases[index]
        search = Search(plan, direct.DirectStudy(prior, case), profiles, material)
        need((span["spring_index"], span["material_ppm"]) == (index, material) and
             all(r["sign"] == 1 for r in span["outer_gap_cover"]), "same old order certificates")
        initial = span["joint_ppm"]
        low, high = initial, span["point"]["attainable_at_joint_ppm"]
        point = Q(span["point"]["common"]), Q(span["point"]["rpm"])
        need(type(high) is int and high > low, "inherited strict enclosure")
        high_source = next(r for r in span["point"]["outer_search"] if r["joint_ppm"] == high)
        comparisons = [(search.outer, high, high_source), *[(pair, low, r) for pair, r in
                       zip(pairwise(profiles), span["point"]["adverse_adjacent"], strict=True)]]
        need(all(p["sign"] == -1 for _, _, p in comparisons), "inherited strict full reversal at the endpoint")
        upper = {"point": point, "comparisons": [{"pair": pair, "joint_ppm": j, "lower_gap": p["lower_gap"],
                                                   "trials": p["trials"]} for pair, j, p in comparisons]}
        warm = search.restore(span["outer_gap_cover"])
        lower = [{k: v for k, v in p.items() if k != "sign"} for p in span["outer_gap_cover"]]
        attempted, unresolved = [], set()
        for _ in range(plan["maximum_queries_per_case"]):
            query = next_query(low, high, unresolved, plan["target_bracket_ppm"])
            if query is None:
                break
            status, proof, counts, new_warm = search.probe(query, warm, tuple(map(Q, upper["point"])))
            entry = {"joint_ppm": query, "status": status, **counts}
            if status == "excluded":
                low, lower, warm = query, proof, new_warm
                entry["cells_certified"] = len(proof)
            elif status == "attainable":
                high, upper = query, proof
                entry["point"] = proof["point"]
            else:
                unresolved.add(query)
                entry["detail"] = proof
            entry["certificate_sha256"] = sha256(encode(proof)).hexdigest()
            attempted.append(entry)
        rows.append({"spring_index": index, "material_ppm": material,
                     "nominal_N_m_per_rad": span["nominal_N_m_per_rad"], "initial_ppm": [initial, span["point"]["attainable_at_joint_ppm"]],
                     "excluded_through_ppm": low, "attainable_at_ppm": high, "target_met": high-low <= plan["target_bracket_ppm"],
                     "queries": attempted, "lower_cover": lower, "upper_witness": upper})
        print(f"Finished case {index}/{material} at {low}–{high} ppm", file=sys.stderr, flush=True)
    return marker | {"profiles": profiles, "roles": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, bound, roles, old, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh domain reversal comparison")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned domain reversal method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, bound, roles, old, marker))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first domain reversal capture")
    if args.action == "replay":
        need(result.read_bytes() == encode(evaluate(plan, bound, roles, old, marker)), "byte-identical domain search")
        print(args.study_sha256)
    else:
        from audit_domain import audit
        report = audit(plan, bound, roles, old, marker, read(result))
        sys.stdout.buffer.write(encode(report | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
