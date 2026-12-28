"""Enclose independent shaft-speed mismatch at six prior reversal witnesses."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-clock-calibration-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/blade-clock-calibration-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_mismatch.py", "audit_mismatch.py", "tests/test_mismatch.py")

sys.path.insert(0, str(PARENT))
import run_calibration as calibration
from run_calibration import claim, digest, direct, domain, eigen_limits, encode, need, read, square_root, trial_fields


def bind():
    plan = read(HERE / "protocol.json")
    receipt_pin = plan["calibration_receipt_sha256"]
    need(digest(RECEIPT) == receipt_pin, "pinned clock calibration receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS" and receipt["exact_replay"]
         and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()), "verified clock inputs")
    inherited, bound, roles, _, method = calibration.bind()
    outcome = PARENT / "results/study.json"
    need(digest(outcome) == receipt["study_sha256"] and digest(PARENT / "freeze.json") == receipt["freeze_sha256"]
         and read(PARENT / "freeze.json") == method, "pinned clock outcomes and method")
    keep = ("gain_modes", "gain_error_fraction", "reading_error_Hz", "square_root_fraction_bits", "speed_domain_rpm")
    freeze = {"study": plan["study"], "calibration_receipt_sha256": receipt_pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan | {k: inherited[k] for k in keep}, bound, roles, read(outcome), freeze


class Compare:
    def __init__(self, plan, solver, profiles, material, arm, mode, frequency_scale, pi):
        self.plan, self.solver, self.profiles = plan, solver, profiles
        self.common, self.nominal = map(Q, arm["upper_witness"]["point"])
        ppm = solver.plan["fraction_scale"]
        self.material = Q(material, ppm)
        self.joint = Q(arm["attainable_at_ppm"], ppm)
        self.error = 2*Q(plan["reading_error_Hz"])
        gamma = Q(plan["gain_error_fraction"])
        self.l, self.u = 1-gamma, 1-gamma if mode == "shared" else 1+gamma
        self.grid = 1 << plan["square_root_fraction_bits"]
        low, high = square_root(frequency_scale, self.grid)
        self.units = low/(2*pi[1]), high/(2*pi[0])
        self.frequency = lru_cache(maxsize=256)(self.frequency)

    def band(self, width):
        spread = Q(width, self.plan["width_scale_per_rpm"])
        low, high = map(Q, self.plan["speed_domain_rpm"])
        return max(low, self.nominal-spread), min(high, self.nominal+spread)

    def frequency(self, profile, s, t, speed):
        name = self.profiles[profile]
        flex = 1+self.material*(2*s-1)
        spring = self.solver.case.alpha*(1+self.joint*(2*t-1))
        family, = self.solver.fresh((name,), (flex,), (spring,), self.common, speed)
        a, b = eigen_limits(self.solver, name, family, self.common, speed, flex, spring, lower_needed=True)
        low = square_root(a, self.grid)[0]*self.units[0]
        high = square_root(b, self.grid)[1]*self.units[1]
        return {"Hz": (low, high), "trial": trial_fields([family])[0]}

    def compare_middle(self, s, t, speeds, a, c):
        q, r = speeds
        low = self.frequency(1, s, t, q)
        high = self.frequency(1, s, t, r)
        first = self.l*a["Hz"][0]-self.u*high["Hz"][1]
        second = self.l*low["Hz"][0]-self.u*c["Hz"][1]
        proof = {"middle": (s,t), "at_low_speed": low, "at_high_speed": high, "gap_lower_Hz": (first,second)}
        return min(first,second) > self.error, proof

    def probe(self, width):
        speeds = self.band(width)
        a = self.frequency(0, Q(1), Q(1), speeds[0])
        c = self.frequency(2, Q(0), Q(0), speeds[1])
        head = {"width_units":width, "speeds_rpm":speeds, "outboard":a, "complement":c}
        outer = self.l**2*a["Hz"][1]-self.u**2*c["Hz"][0]
        if outer <= (self.l+self.u)*self.error:
            return "excluded", head | {"kind":"outer", "outer_upper_Hz":outer}

        lo, hi = Q(0), Q(1)
        for _ in range(self.plan["diagonal_bisections"]):
            mid = (lo+hi)/2
            ok, proof = self.compare_middle(mid if self.material else Q(0), mid, speeds, a, c)
            if ok:
                return "attainable", head | proof
            first, second = proof["gap_lower_Hz"]
            if first < second:
                hi = mid
            else:
                lo = mid

        pending = [((Q(0),Q(0),Q(1),Q(1)),0)]
        cover = []
        for _ in range(self.plan["middle_tile_budget"]):
            if not pending:
                return "excluded", head | {"kind":"middle_cover", "tiles":cover}
            tile, depth = pending.pop()
            x,y,z,w = tile
            soft = self.frequency(1,x,y,speeds[1])
            stiff = self.frequency(1,z,w,speeds[0])
            first = self.l*a["Hz"][1]-self.u*soft["Hz"][0]
            second = self.l*stiff["Hz"][1]-self.u*c["Hz"][0]
            if min(first,second) <= self.error:
                cover.append({"tile":tile,"soft_high":soft,"stiff_low":stiff,"gap_upper_Hz":(first,second)})
                continue
            midx,midy = (x+z)/2,(y+w)/2
            ok, proof = self.compare_middle(midx,midy,speeds,a,c)
            if ok:
                return "attainable", head | proof
            if depth >= self.plan["middle_depth_budget"]:
                return "unresolved", {"reason":"middle_depth","tile":tile}
            children = ((x,y,midx,w),(midx,y,z,w)) if self.material and depth % 2 else ((x,y,z,midy),(x,midy,z,w))
            pending.extend((child,depth+1) for child in children)
        if not pending:
            return "excluded", head | {"kind":"middle_cover", "tiles":cover}
        return "unresolved", {"reason":"middle_budget","next_tile":pending[-1][0]}


def search(plan, compare):
    low, high = 0, plan["maximum_width_units"]
    state, lower = compare.probe(low)
    top, upper = compare.probe(high)
    history = []
    if state != "attainable":
        return {"status":"unresolved_zero","zero_status":state,"zero":lower,"maximum_status":top,"maximum":upper}
    if top != "excluded":
        return {"status":"upper_open","lower":upper if top=="attainable" else lower,"maximum":upper,"maximum_status":top}
    unsigned = set()
    for _ in range(plan["maximum_queries"]):
        point = domain.next_query(low, high, unsigned, plan["target_bracket_units"])
        if point is None:
            break
        status, proof = compare.probe(point)
        event = {"width_units":point,"status":status,"proof_sha256":sha256(encode(proof)).hexdigest()}
        if status == "attainable":
            low,lower = point,proof
        elif status == "excluded":
            high,upper = point,proof
        else:
            unsigned.add(point)
            event["detail"] = proof
        history.append(event)
    return {"status":"bracketed", "attainable_units":low, "excluded_units":high, "target_met":high-low<=plan["target_bracket_units"],
            "lower":lower,"upper":upper,"queries":history}


def evaluate(plan, bound, roles, previous, marker):
    base,inputs,_ = bound
    _,geometry,_,steady,_ = inputs
    pi = tuple(map(Q,steady["pi_enclosure"]))
    scale = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    cases = direct.shared.spring_cases(inputs)
    profiles = previous["profiles"]
    rows = []
    for (index, material), old in zip(roles,previous["roles"],strict=True):
        solver = direct.DirectStudy(base,cases[index])
        arms = {}
        for mode in plan["gain_modes"]:
            previous_arm = old["arms"][mode]
            comparison = Compare(plan,solver,profiles,material,previous_arm,mode,scale,pi)
            arms[mode] = search(plan,comparison)
            print(f"Finished {index}/{material} {mode}: {arms[mode]['status']}",file=sys.stderr,flush=True)
        rows.append({"spring_index":index,"material_ppm":material,"arms":arms})
    return marker | {"profiles":profiles,"roles":rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,bound,roles,previous,freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh speed mismatch study")
        claim(FREEZE,freeze)
        print(digest(FREEZE))
        return
    need(args.freeze_sha256 == digest(FREEZE) and read(FREEZE) == freeze, "pinned speed mismatch method")
    marker = {"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,result = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(result,evaluate(plan,bound,roles,previous,marker))
        print(digest(result))
        return
    need(read(first) == marker and digest(result) == args.study_sha256, "pinned speed mismatch capture")
    if args.action == "replay":
        need(result.read_bytes() == encode(evaluate(plan,bound,roles,previous,marker)), "byte-identical speed mismatch result")
        print(args.study_sha256)
    else:
        from audit_mismatch import audit
        value = audit(plan,bound,roles,previous,read(result),marker) | {"study_sha256":args.study_sha256}
        sys.stdout.buffer.write(encode(value))


if __name__=="__main__":
    main()
