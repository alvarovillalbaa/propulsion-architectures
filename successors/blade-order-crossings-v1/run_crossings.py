"""Track continuous first-flap gaps along the captured rotating reversals."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.with_name("blade-joint-scatter-v1.0.1")))
import run_direct as direct
from run_joint import adverse, claim, digest, encode, need, read, trial_fields

FILES = ("README.md", "protocol.json", "run_crossings.py", "audit_crossings.py")
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"


def bind():
    plan = read(HERE / "protocol.json")
    bound, frozen = direct.bind()
    direct.admit(frozen, plan["evaluator_freeze_sha256"])
    _, prior = direct.original.bind()
    marker = direct.original.admit(prior, frozen["parent_freeze_sha256"])
    saved = direct.original.recorded(marker, plan["parent_study_sha256"])
    roles = {
        (index, row["rigidity_ppm"]): row for index, spring in enumerate(saved["springs"])
        for row in spring["rows"] if row["reversal_witness"] and Q(row["reversal_witness"]["rpm"]) > 0
    }
    need(tuple(roles) == tuple(map(tuple, plan["roles"])), "complete positive-speed witness population")
    need(plan["speed_domain_rpm"] == bound[0]["speed_range_rpm"], "inherited speed domain")
    freeze = {"study": plan["study"], "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, bound, roles, freeze


def unknown_groups(segments):
    first = None
    for i, cell in enumerate(segments):
        if cell["sign"] == 0 and first is None:
            first = i
        if cell["sign"] != 0 and first is not None:
            yield first, i
            first = None
    if first is not None:
        yield first, len(segments)


class FixedPath:
    def __init__(self, solver, pair, common, scales, springs):
        self.solver, self.pair, self.common = solver, pair, common
        self.scales, self.springs = scales, springs

    def gap(self, family, lo, hi, reverse):
        return self.solver.margin(family, self.pair, (self.common, lo, self.common, hi),
                                  self.scales, self.springs, reverse)

    def fresh(self, speed):
        return self.solver.fresh(self.pair, self.scales, self.springs, self.common, speed)

    def cover(self, domain, width):
        pending = [(*domain, None)]
        segments = []
        while pending:
            lo, hi, family = pending.pop()
            midpoint = (lo + hi) / 2
            signed = None if family is None else self.sign(family, lo, hi)
            if signed is None:
                family = self.fresh(midpoint)
                signed = self.sign(family, lo, hi)
            if signed is not None:
                sign, gap = signed
                segments.append({"rpm": [lo, hi], "sign": sign, "lower_gap": gap, "trials": trial_fields(family)})
            elif hi - lo <= width:
                segments.append({"rpm": [lo, hi], "sign": 0, "trials": trial_fields(family)})
            else:
                pending.extend(((midpoint, hi, family), (lo, midpoint, family)))
        return segments

    def sign(self, family, lo, hi):
        for sign in (1, -1):
            gap = self.gap(family, lo, hi, sign == -1)
            if gap is not None and gap > 0:
                return sign, gap
        return None

    def spectral_point(self, rpm):
        family = self.fresh(rpm)
        eigenvalues = []
        for name, trial, scale, spring in zip(self.pair, family, self.scales, self.springs, strict=True):
            rigidity = self.common * scale
            forms = direct.at_spring(trial, spring / rigidity, direct.BEAM.value)
            beta = self.solver.reference_bound(name, rigidity, spring)
            lower, upper = [], []
            for speed in self.solver.speed_limits(rpm, rpm):
                k = speed / rigidity
                ritz = rigidity * direct.shared.parent.ritz(forms, k)
                denominator = forms["mass"]**3 * (1 - beta * ritz)
                need(denominator > 0, "positive point residual denominator")
                correction = rigidity * direct.BEAM.value(forms["numerator"], k) / denominator
                lower.append(ritz - correction)
                upper.append(ritz)
            eigenvalues.append((min(lower), max(upper)))
        return {"rpm": rpm, "trials": trial_fields(family), "eigenvalues": eigenvalues}

    def crossing(self, domain, lo, hi, offsets, left, right):
        result = {"rpm": [lo, hi], "endpoint_signs": [left, right], "classification": "undecided", "attempts": []}
        if left * right != -1:
            return result
        result["classification"] = "at_least_one"
        a, b = (self.spectral_point(speed) for speed in (lo, hi))
        for offset in offsets:
            before = self.spectral_point(max(domain[0], lo - offset))
            after = self.spectral_point(min(domain[1], hi + offset))
            bounds = slope_bounds(before, a, b, after)
            result["attempts"].append({"offset_rpm": offset, "points": [before, a, b, after], "gap_slope": bounds})
            if (left == 1 and bounds[1] < 0) or (left == -1 and bounds[0] > 0):
                result["classification"] = "unique"
                break
        return result


def slope_bounds(before, a, b, after):
    def secant(q, p, index, low):
        return (q["eigenvalues"][index][low] - p["eigenvalues"][index][1 - low]) / (q["rpm"]**2 - p["rpm"]**2)

    return (secant(after, b, 1, 0) - secant(a, before, 0, 1),
            secant(a, before, 1, 1) - secant(after, b, 0, 0))


def evaluate(plan, bound, roles, pin):
    old_plan, inputs, _ = bound
    cases = direct.shared.spring_cases(inputs)
    domain = tuple(map(Q, plan["speed_domain_rpm"]))
    paths = []
    for (index, material), row in roles.items():
        case = cases[index]
        joint = row["joint_reversal_ppm"]
        witness = row["reversal_witness"]
        common, rpm = Q(witness["common"]), Q(witness["rpm"])
        scales, springs = adverse(case.alpha, Q(material, old_plan["fraction_scale"]), Q(joint, old_plan["fraction_scale"]))
        solver = direct.DirectStudy(old_plan, case)
        for pair in case.pairs:
            path = FixedPath(solver, pair, common, scales, springs)
            cells = path.cover(domain, plan["terminal_width_rpm"])
            groups = [path.crossing(domain, cells[i]["rpm"][0], cells[j - 1]["rpm"][1], plan["slope_offsets_rpm"],
                                    cells[i - 1]["sign"] if i else 0, cells[j]["sign"] if j < len(cells) else 0)
                      for i, j in unknown_groups(cells)]
            paths.append({"spring_index": index, "material_ppm": material, "joint_ppm": joint, "common": common,
                          "nominal_N_m_per_rad": case.alpha * inputs[1]["flap_rigidity_N_m2"] / inputs[1]["span_m"],
                          "witness_rpm": rpm, "witness_pair": witness["pair"], "pair": pair,
                          "segments": cells, "crossing_groups": groups})
    return {"study": plan["study"], "freeze_sha256": pin, "parent_study_sha256": plan["parent_study_sha256"], "paths": paths}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, bound, roles, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    pin = args.freeze_sha256
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "pinned crossing method")
    result_path = OUT / "study.json"
    marker = {"study": plan["study"], "freeze_sha256": pin}
    if args.action == "capture":
        claim(OUT / "first-attempt.json", marker)
        claim(result_path, evaluate(plan, bound, roles, pin))
        print(digest(result_path))
        return
    need(read(OUT / "first-attempt.json") == marker and digest(result_path) == args.study_sha256, "pinned first crossing result")
    if args.action == "replay":
        need(encode(evaluate(plan, bound, roles, pin)) == result_path.read_bytes(), "byte-identical replay")
        print(args.study_sha256)
    else:
        from audit_crossings import audit
        report = audit(plan, bound, roles, read(result_path), marker)
        sys.stdout.buffer.write(encode(report | {"study_sha256": args.study_sha256, "freeze_sha256": pin}))


if __name__ == "__main__":
    main()
