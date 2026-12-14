"""Certify a first-flap reversal with correlated or separate gain errors."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-resolved-reversal-v1")
sys.path.insert(0, str(PARENT))
import run_resolved as resolved
from run_resolved import claim, digest, direct, domain, eigen_limits, encode, initial_points, need, read, square_root, trial_fields

RECEIPT = OWNER / "docs/results/2026/12-02/blade-resolved-reversal-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_calibration.py", "audit_calibration.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["resolved_receipt_sha256"], "pinned reading resolution receipt")
    proof = read(RECEIPT)
    need(proof["status"] == proof["independent_audit"]["status"] == "PASS"
         and all(digest(OWNER / p) == h for p,h in proof["files_sha256"].items()), "verified prior proof inputs")
    old_plan, bound, roles, _, old_method = resolved.bind()
    outcome = PARENT / "results/study.json"
    need(digest(PARENT / "freeze.json") == proof["freeze_sha256"]
         and read(PARENT / "freeze.json") == old_method and digest(outcome) == proof["study_sha256"],
         "pinned additive-only capture and method")
    freeze = {"study":plan["study"], "resolved_receipt_sha256":plan["resolved_receipt_sha256"],
              "files_sha256":{p:digest(HERE / p) for p in FILES}}
    keep = ("common_rigidity_factor","speed_domain_rpm","square_root_fraction_bits","reading_error_Hz")
    return plan | {k:old_plan[k] for k in keep}, bound, roles, read(outcome), freeze


def multipliers(mode, gamma, outer):
    if mode == "shared":
        return 1-gamma,Q(0)
    return (1+gamma**2, 2*gamma) if outer else (Q(1),gamma)


class CalibrationSearch(resolved.ResolvedSearch):
    def __init__(self, plan, solver, profiles, material, scale, pi, mode):
        super().__init__(plan,solver,profiles,material,scale,pi)
        self.mode = mode
        self.gamma = Q(plan["gain_error_fraction"])

    def check(self, pair, box, joint, family, reverse):
        scales, springs = self.offsets(joint)
        gap = self.solver.margin(family,pair,box,scales,springs,reverse=reverse)
        if gap is None or reverse and gap <= 0:
            return None
        outer = tuple(pair) == self.outer
        if not reverse and gap >= 0:
            difference = total = Q(0)
        else:
            side = int(reverse)
            roots = [square_root(eigen_limits(self.solver,name,trial,*box[:2],flex,spring,
                                              lower_needed=not reverse)[side],self.grid)[side]
                     for name,trial,flex,spring in zip(pair,family,scales,springs,strict=True)]
            root_sum = sum(roots)
            if not root_sum:
                return None
            difference = (gap*self.units[0] if reverse else -gap*self.units[1])/root_sum
            total = root_sum*self.units[side]
        a,b = multipliers(self.mode,self.gamma,outer)
        value = a*difference-b*total
        limit = self.adjacent*(2 if outer else 1)
        if (value > limit if reverse else value <= limit):
            return {"eigenvalue_gap_lower":gap,"difference_bound_Hz":difference,
                    "frequency_sum_bound_Hz":total,"calibrated_margin_bound_Hz":value,
                    "trials":trial_fields(family)}
        return None


def sweep(plan, search, old, upper_limit):
    point = tuple(map(Q,old["upper_witness"]["point"]))
    low, high, upper = old["excluded_through_ppm"], None, None
    warm = search.restore(old["lower_cover"])
    lower = []
    for box,family in warm:
        proof = search.check(search.outer,box,low,family,False)
        need(proof is not None, "additive-only exclusion also excludes the calibrated order")
        lower.append({"box":box,**proof})
    seeds = []
    for j in initial_points(plan,old,upper_limit):
        upper = search.reversal(j,point)
        seeds.append([j,upper is not None])
        if upper is not None:
            high = j
            break
    unsigned, trace = set(), []
    if high is not None:
        for _ in range(plan["maximum_queries_per_case"]):
            j = domain.next_query(low,high,unsigned,plan["target_bracket_ppm"])
            if j is None:
                break
            status,proof,counts,updated = search.probe(j,warm,tuple(map(Q,upper["point"])))
            step = {"joint_ppm":j,"status":status,**counts,"proof_sha256":sha256(encode(proof)).hexdigest()}
            if status == "excluded":
                low,lower,warm = j,proof,updated
            elif status == "attainable":
                high,upper = j,proof
            else:
                unsigned.add(j)
                step["detail"] = proof
            trace.append(step)
    return {"initial_upper_checks":seeds,"queries":trace,"excluded_through_ppm":low,
            "attainable_at_ppm":high,"target_met":high is not None and high-low <= plan["target_bracket_ppm"],
            "lower_cover":lower,"upper_witness":upper}


def evaluate(plan,bound,roles,previous,marker):
    base,inputs,_ = bound
    _,geometry,_,steady,_ = inputs
    cases = direct.shared.spring_cases(inputs)
    profiles = previous["profiles"]
    scale = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    pi = tuple(map(Q,steady["pi_enclosure"]))
    rows = []
    for (index,material),prior in zip(roles,previous["roles"],strict=True):
        need((index,material) == (prior["spring_index"],prior["material_ppm"]), "same three beam cases")
        arms = {}
        solver = direct.DirectStudy(base,cases[index])
        for mode in plan["gain_modes"]:
            search = CalibrationSearch(plan,solver,profiles,material,scale,pi,mode)
            arms[mode] = sweep(plan,search,prior,base["maximum_joint_scatter_ppm"])
            arm = arms[mode]
            print(f"Finished {index}/{material} {mode} at {arm['excluded_through_ppm']}–{arm['attainable_at_ppm']} ppm",
                  file=sys.stderr,flush=True)
        a,b = arms["shared"],arms["independent"]
        gap = None
        if a["attainable_at_ppm"] is not None and b["attainable_at_ppm"] is not None:
            gap = [max(0,b["excluded_through_ppm"]-a["attainable_at_ppm"]),
                   b["attainable_at_ppm"]-a["excluded_through_ppm"]]
            need(0 <= gap[0] <= gap[1], "the independent gain set includes shared gains")
        rows.append({"spring_index":index,"material_ppm":material,"nominal_N_m_per_rad":prior["nominal_N_m_per_rad"],
                     "independent_minus_shared_ppm":gap,"arms":arms})
    return marker | {"profiles":profiles,"roles":rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,bound,roles,previous,method = bind()
    if args.action == "seal":
        need(not OUT.exists() and not FREEZE.exists(), "fresh clock calibration study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned calibration method")
    marker = {"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT / "first-attempt.json",OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(result,evaluate(plan,bound,roles,previous,marker))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned first calibration result")
    if args.action == "replay":
        need(result.read_bytes() == encode(evaluate(plan,bound,roles,previous,marker)), "byte-identical calibration replay")
        print(args.study_sha256)
    else:
        from audit_calibration import audit
        checked = audit(plan,bound,roles,previous,read(result),marker)
        sys.stdout.buffer.write(encode(checked | marker | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
