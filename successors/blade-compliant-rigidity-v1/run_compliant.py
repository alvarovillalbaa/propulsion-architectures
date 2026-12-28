"""Certify the rigidity tolerance of the existing five spring-mounted beams."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise
from pathlib import Path
import sys

from compliant import at_spring, find_bracket, order_margin, trial_family

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-root-spring-v1.0.1")
PRIOR = HERE.with_name("blade-root-spring-v1")
sys.path[:0] = [str(PARENT), str(PRIOR)]
import run_corrected as parent
from lineage import beam, spin
from root_model import defect, forms, matrices, ritz, trial
from run_corrected import claim, digest, encode, need, read

RECEIPT = OWNER / "docs/results/2026/11-27/blade-root-spring-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "compliant.py", "run_compliant.py", "audit_compliant.py",
          "tests/test_compliant.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["root_receipt_sha256"], "pinned root-spring receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
         "unchanged accepted root-spring artifacts")
    prior = read(PARENT / "protocol.json")
    accepted = parent.bind(prior)
    f = PARENT / "freeze.json"
    need(read(f) == parent.freeze_record(prior)
         and parent.MARKER.read_bytes() == encode(parent.marker(digest(f))), "unchanged corrected root method")
    geometry, models, steady, _ = parent.source(accepted)
    outcomes = read(parent.RESULT)
    need(plan["spring_alpha"] == accepted["root_stiffness_KL_over_EI"]
         and plan["point_rpm"] == accepted["rpm_points"]
         and plan["speed_range_rpm"] == [accepted["rpm_band_edges"][0], accepted["rpm_band_edges"][-1]]
         and outcomes["band_profiles"] == steady["profiles"] and digest(f) == outcomes["freeze_sha256"],
         "same springs, speed domain and profile order")
    freeze = {"study": plan["study"], "root_receipt_sha256": plan["root_receipt_sha256"],
              "root_study_sha256": digest(parent.RESULT), "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return plan, geometry, models, steady, outcomes, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned compliant-rigidity method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    file = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "original compliant-rigidity capture")
    need(digest(file) == pin, "externally pinned compliant-rigidity study")
    return read(file)


def trial_fields(rows):
    return [{key: row[key] for key in ("theta", "g")} for row in rows]


class SpringCase:
    def __init__(self, plan, geometry, models, steady, case, spectral, operators, polys):
        self.plan, self.models, self.steady, self.case = plan, models, steady, case
        self.spectral, self.operators, self.polys = spectral, operators, polys
        self.alpha = Q(case["alpha"])
        self.pairs = tuple(pairwise(steady["profiles"]))
        self.factor = geometry["flap_rigidity_N_m2"] / (geometry["structural_line_density_kg_m"] * geometry["span_m"]**4)
        self.pi = list(map(Q, steady["pi_enclosure"]))
        self.moments = {name: beam.power_moments(entry["cells"], 3)[0] for name, entry in models.items()}
        self.families = {}
        self.bands = [b for b in case["bands"] if not b["split"]]
        ends = [list(map(Q, r["rpm"])) for r in self.bands]
        need(ends[0][0] == plan["speed_range_rpm"][0] and ends[-1][1] == plan["speed_range_rpm"][-1]
             and all(l < r for l, r in ends)
             and all(a[1] == b[0] for a, b in pairwise(ends)), "complete inherited speed partition")

    def beta(self, name, a):
        t = self.alpha / a
        row = self.case["stationary"][name]["trial"]
        p = Q(row["elastic"]) + (t - self.alpha) * Q(row["theta"])**2
        m = self.moments[name]
        bound = min(m[3]/3, m[3]/3 + m[2]/t - Q(row["mass"]) / p)
        need(bound > 0, "positive second inverse bound")
        return bound

    def inherited(self, group, name, a):
        key = (tuple(group["rpm"]), name)
        if key not in self.families:
            self.families[key] = trial_family(self.models[name]["cells"], group["trials"][name], self.alpha,
                                              forms, self.spectral.multiply)
        return at_spring(self.families[key], self.alpha / a)

    def fresh(self, name, a, target):
        effective = self.alpha / a
        angle, g = trial(self.steady, self.spectral, self.polys, self.operators[name], effective, target / a)
        return {"theta": angle, "g": g} | forms(self.models[name]["cells"], angle, g, effective, self.spectral.multiply)

    def speeds(self, l, r):
        return beam.k_interval(l, r, self.pi, self.factor)

    def prove(self, units):
        e = Q(units, self.plan["fraction_scale"])
        scales = (1 + e, 1 - e)
        proved = []
        for pair in self.pairs:
            betas = tuple(self.beta(name, a) for name, a in zip(pair, scales, strict=True))

            def witness(rows, rpm):
                gap = order_margin(rows, betas, scales, self.speeds(rpm, rpm), ritz, defect, reverse=True)
                if gap is not None and gap > 0:
                    return {"pair": pair, "rpm": rpm, "lower_reversed_gap": gap, "trials": trial_fields(rows)}
                return None

            for group in self.case["points"]:
                rpm = Q(group["rpm"][0])
                rows = [self.inherited(group, name, a) for name, a in zip(pair, scales, strict=True)]
                refuted = witness(rows, rpm)
                if refuted:
                    return "reversed", refuted

            def visit(l, r, depth, group=None):
                midpoint = (l + r) / 2
                speeds = self.speeds(l, r)
                if group:
                    rows = [self.inherited(group, name, a) for name, a in zip(pair, scales, strict=True)]
                else:
                    target = sum(self.speeds(midpoint, midpoint)) / 2
                    rows = [self.fresh(name, a, target) for name, a in zip(pair, scales, strict=True)]
                gap = order_margin(rows, betas, scales, speeds, ritz, defect)
                record = {"pair": pair, "rpm": [l, r], "lower_ordered_gap": gap,
                          "trials": trial_fields(rows), "depth": depth}
                if gap is not None and gap > 0:
                    proved.append(record)
                    return None
                for rpm in (l, midpoint, r):
                    refuted = witness(rows, rpm)
                    if refuted:
                        return "reversed", refuted
                if depth == self.plan["maximum_bisection_depth"]:
                    return "unresolved", record
                return visit(l, midpoint, depth+1) or visit(midpoint, r, depth+1)

            for group in self.bands:
                l, r = map(Q, group["rpm"])
                stopped = visit(l, r, 0, group)
                if stopped:
                    return stopped
        return "ordered", proved

    def calculate(self):
        @cache
        def evaluated(units):
            return self.prove(units)

        search = []

        def probe(units):
            state, _ = evaluated(units)
            if not any(units == k for k, _ in search):
                search.append((units, state))
            return state

        lo, hi = find_bracket(probe, self.plan["max_tolerance_units"])
        return {"alpha": self.alpha, "root_stiffness_N_m_per_rad": self.case["root_stiffness_N_m_per_rad"],
                "ordered_units": lo, "strict_reversal_units": hi, "search": search,
                "ordered_cover": evaluated(lo)[1], "reversal_witness": evaluated(hi)[1] if hi is not None else None}


def evaluate(plan, geometry, models, steady, outcomes, pin):
    spectral = spin.trial_library(steady["trial_library"])
    polys = beam.basis(steady["band_curvature_degree"])
    operators = {name: matrices(polys, entry["cells"], spectral.multiply) for name, entry in models.items()}
    return {"study": plan["study"], "freeze_sha256": pin, "fraction_scale": plan["fraction_scale"],
            "spring_cases": [SpringCase(plan, geometry, models, steady, case, spectral, operators, polys).calculate()
                             for case in outcomes["cases"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *context, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh compliant-rigidity study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(*context, args.freeze_sha256)
    file = OUT / "study.json"
    if args.action == "capture":
        claim(file, result)
    else:
        need(file.read_bytes() == encode(result), "byte-identical compliant-rigidity replay")
    print(digest(file))


if __name__ == "__main__":
    main()
