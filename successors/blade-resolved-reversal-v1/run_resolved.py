"""Certify a full first-flap reversal at a prescribed hertz resolution."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from math import isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRIOR = HERE.with_name("blade-domain-reversal-v1")
sys.path.insert(0, str(PRIOR))
import run_domain as domain
from run_domain import claim, digest, direct, encode, need, read, trial_fields

RECEIPT = OWNER / "docs/results/2026/12-02/blade-domain-reversal-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_resolved.py", "audit_resolved.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["domain_receipt_sha256"], "pinned domain reversal receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
         and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()), "verified prior proof inputs")
    old_plan, bound, roles, _, method = domain.bind()
    outcome = PRIOR / "results/study.json"
    need(digest(PRIOR / "freeze.json") == receipt["freeze_sha256"]
         and read(PRIOR / "freeze.json") == method and digest(outcome) == receipt["study_sha256"],
         "pinned continuous-domain result")
    freeze = {"study": plan["study"], "domain_receipt_sha256": plan["domain_receipt_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan | {k: old_plan[k] for k in ("common_rigidity_factor", "speed_domain_rpm")}, bound, roles, read(outcome), freeze


def square_root(x, grid):
    root = isqrt(x.numerator*grid**2 // x.denominator)
    return Q(root, grid), Q(root + (Q(root, grid)**2 < x), grid)


def eigen_limits(solver, name, trial, common, speed, factor, spring, lower_needed):
    flex = common*factor
    forms = direct.at_spring(trial, spring/flex, direct.BEAM.value)
    values = []
    for k in dict.fromkeys(solver.speed_limits(speed, speed)):
        upper = flex * direct.shared.parent.ritz(forms, k/flex)
        lower = Q(0)
        if lower_needed:
            beta = solver.reference_bound(name, flex, spring)
            gap = 1-beta*upper
            if gap > 0:
                error = flex * direct.BEAM.value(forms["numerator"], k/flex)/(trial.mass**3*gap)
                lower = max(Q(0), upper-error)
        values.append((lower, upper))
    return min(a for a, _ in values), max(b for _, b in values)


class ResolvedSearch(domain.Search):
    def __init__(self, plan, solver, profiles, material, scale, pi):
        super().__init__(plan, solver, profiles, material)
        self.grid = 1 << plan["square_root_fraction_bits"]
        a, b = square_root(scale, self.grid)
        self.units = a/(2*pi[1]), b/(2*pi[0])
        self.adjacent = 2*Q(plan["reading_error_Hz"])

    def check(self, pair, box, joint, family, reverse):
        scales, springs = self.offsets(joint)
        gap = self.solver.margin(family, pair, box, scales, springs, reverse=reverse)
        if gap is None or reverse and gap <= 0:
            return None
        if not reverse and gap >= 0:
            hz = Q(0)
        else:
            # At a point use the upper roots. Across a box use lower roots at its lower corner.
            side = int(reverse)
            roots = [square_root(eigen_limits(self.solver, name, trial, *box[:2], flex, spring,
                                              lower_needed=not reverse)[side], self.grid)[side]
                     for name, trial, flex, spring in zip(pair, family, scales, springs, strict=True)]
            if not sum(roots):
                return None
            hz = (gap*self.units[0] if reverse else -gap*self.units[1])/sum(roots)
        limit = self.adjacent * (2 if tuple(pair) == tuple(self.outer) else 1)
        if (reverse and hz > limit) or (not reverse and hz <= limit):
            return {"eigenvalue_gap_lower": gap, "separation_Hz": hz, "trials": trial_fields(family)}
        return None


def initial_points(plan, prior, maximum):
    upper = prior["attainable_at_ppm"]
    return list(dict.fromkeys([*(min(upper+i, maximum) for i in plan["initial_upper_increments_ppm"]), maximum]))


def evaluate(plan, bound, roles, prior, marker):
    base, inputs, _ = bound
    _, geometry, _, steady, _ = inputs
    cases = direct.shared.spring_cases(inputs)
    profiles = prior["profiles"]
    scale = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    pi = tuple(map(Q, steady["pi_enclosure"]))
    rows = []
    for (index, material), old in zip(roles, prior["roles"], strict=True):
        need((index, material) == (old["spring_index"], old["material_ppm"]), "same three beam cases")
        search = ResolvedSearch(plan, direct.DirectStudy(base, cases[index]), profiles, material, scale, pi)
        point = tuple(map(Q, old["upper_witness"]["point"]))
        strict = old["attainable_at_ppm"]
        control = search.check(search.outer, (*point, *point), strict, search.fresh(search.outer, strict, point), False)

        low, high, upper = old["excluded_through_ppm"], None, None
        warm = search.restore(old["lower_cover"])
        lower = []
        for box, family in warm:
            proof = search.check(search.outer, box, low, family, False)
            need(proof is not None, "strict exclusion also excludes resolved reversal")
            lower.append({"box": box, **proof})
        seeds = []
        for j in initial_points(plan, old, base["maximum_joint_scatter_ppm"]):
            upper = search.reversal(j, point)
            seeds.append([j, upper is not None])
            if upper is not None:
                high = j
                break

        unsigned, trace = set(), []
        if high is not None:
            for _ in range(plan["maximum_queries_per_case"]):
                j = domain.next_query(low, high, unsigned, plan["target_bracket_ppm"])
                if j is None:
                    break
                status, proof, counts, updated = search.probe(j, warm, tuple(map(Q, upper["point"])))
                step = {"joint_ppm": j, "status": status, **counts, "proof_sha256": sha256(encode(proof)).hexdigest()}
                if status == "excluded":
                    low, lower, warm = j, proof, updated
                elif status == "attainable":
                    high, upper = j, proof
                else:
                    unsigned.add(j)
                    step["detail"] = proof
                trace.append(step)
        rows.append({"spring_index": index, "material_ppm": material,
                     "nominal_N_m_per_rad": old["nominal_N_m_per_rad"], "strict_point_control": control,
                     "initial_upper_checks": seeds, "queries": trace, "excluded_through_ppm": low,
                     "attainable_at_ppm": high, "target_met": high is not None and high-low <= plan["target_bracket_ppm"],
                     "lower_cover": lower, "upper_witness": upper})
        print(f"Finished case {index}/{material} at {low}–{high} ppm", file=sys.stderr, flush=True)
    return marker | {"profiles": profiles, "roles": rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, bound, roles, prior, method = bind()
    if args.action == "seal":
        need(not OUT.exists() and not FREEZE.exists(), "fresh resolved reversal successor")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    pin = args.freeze_sha256
    need(digest(FREEZE) == pin and read(FREEZE) == method, "pinned resolved reversal method")
    marker = {"study": method["study"], "freeze_sha256": pin}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, bound, roles, prior, marker))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first resolved reversal outcome")
    if args.action == "replay":
        need(result.read_bytes() == encode(evaluate(plan, bound, roles, prior, marker)), "byte-identical resolved reversal replay")
        print(args.study_sha256)
    else:
        from audit_resolved import audit
        checked = audit(plan, bound, roles, prior, read(result), marker)
        sys.stdout.buffer.write(encode(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
