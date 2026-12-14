"""Prove stationary order for each matched rotating reversal in the parent capture."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run_direct as direct
from audit_joint import margin
from run_joint import adverse, claim, digest, encode, need, read, trial_fields

PARENT_STUDY = "12f49fda373178bad3a17c0a25af596c5d094c863ef21ebafe09d976ee42d3e0"
DIRECT_FREEZE = "aa430990bf0c79a9cd0b8993896951f7350291f0d2418805d3354ade991ce7cc"
IDENTITY = "ae03/blade-joint-scatter/stationary-control/1.0.0"
ZERO = Q(0)


def load():
    bound, freeze = direct.bind()
    direct.admit(freeze, DIRECT_FREEZE)
    _, inherited = direct.original.bind()
    marker = direct.original.admit(inherited, freeze["parent_freeze_sha256"])
    return bound, direct.original.recorded(marker, PARENT_STUDY)


def selected(saved):
    for i, spring in enumerate(saved["springs"]):
        for item in spring["rows"]:
            witness = item["reversal_witness"]
            if witness and Q(witness["rpm"]) > 0:
                yield i, Q(spring["nominal_root_stiffness_N_m_per_rad"]), item, witness


def capture(bound, saved, pin):
    plan, inputs, _ = bound
    output = []
    cases = direct.shared.spring_cases(inputs)
    for i, nominal, item, witness in selected(saved):
        case = cases[i]
        solver = direct.DirectStudy(plan, case)
        scales, springs = adverse(case.alpha, Q(item["rigidity_ppm"], plan["fraction_scale"]),
                                  Q(item["joint_reversal_ppm"], plan["fraction_scale"]))
        station = next(group for group in case.case["points"] if Q(group["rpm"][0]) == ZERO)
        proven, unresolved = [], []
        for pair in case.pairs:
            inherited = [solver.reused.family(station, name) for name in pair]
            pending = [(solver.low, solver.high, 0)]
            while pending:
                a, b, depth = pending.pop()
                box = a, ZERO, b, ZERO
                family = inherited
                gap = solver.margin(family, pair, box, scales, springs)
                midpoint = (a + b) / 2
                if gap is None or gap <= 0:
                    family = solver.fresh(pair, scales, springs, midpoint, ZERO)
                    gap = solver.margin(family, pair, box, scales, springs)
                if gap is not None and gap > 0:
                    proven.append({"pair": pair, "common": [a, b], "lower_gap": gap, "trials": trial_fields(family)})
                elif depth == plan["maximum_rectangle_depth"]:
                    unresolved.append({"pair": pair, "common": [a, b], "lower_gap": gap})
                else:
                    pending.extend(((midpoint, b, depth + 1), (a, midpoint, depth + 1)))
        output.append({"spring_index": i, "nominal_N_m_per_rad": nominal, "material_ppm": item["rigidity_ppm"],
                       "joint_ppm": item["joint_reversal_ppm"], "reversal_rpm": witness["rpm"],
                       "cover": proven, "unresolved": unresolved})
    return {"study": IDENTITY, "freeze_sha256": pin, "parent_study_sha256": PARENT_STUDY, "rows": output}


def audit(bound, saved, result):
    plan, (_, geometry, models, steady, root), _ = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    eta = geometry["root_m"] / geometry["span_m"]
    eig_scale = geometry["flap_rigidity_N_m2"] / (geometry["structural_line_density_kg_m"] * geometry["span_m"]**4)
    domain = tuple(map(Q, plan["common_rigidity_factor"]))
    pairs = list(zip(steady["profiles"], steady["profiles"][1:]))
    counts = Counter()
    for row, (i, nominal, item, witness) in zip(result["rows"], selected(saved), strict=True):
        material, scatter = item["rigidity_ppm"], item["joint_reversal_ppm"]
        need((row["spring_index"], Q(row["nominal_N_m_per_rad"]), row["material_ppm"], row["joint_ppm"], row["reversal_rpm"])
             == (i, nominal, material, scatter, witness["rpm"]), "same captured reversal")
        alpha = Q(root["cases"][i]["alpha"])
        e, j = (Q(n, plan["fraction_scale"]) for n in (material, scatter))
        stationary = root["cases"][i]["stationary"]

        def gap(proof, names, lot, speed, reverse):
            d = -1 if reverse else 1
            trials = proof["trials"][::-1] if reverse else proof["trials"]
            return margin(models, trials, names, lot, speed, (1 + d*e, 1 - d*e),
                          (alpha*(1 + d*j), alpha*(1 - d*j)), stationary, eta, eig_scale, pi, counts)

        lot = (Q(witness["common"]),) * 2
        speed = (Q(witness["rpm"]),) * 2
        need(tuple(witness["pair"]) in pairs and domain[0] <= lot[0] <= domain[1]
             and ZERO < speed[0] <= plan["speed_range_rpm"][1], "rotating point within the protocol")
        need(gap(witness, witness["pair"][::-1], lot, speed, True) == Q(witness["lower_gap"]) > 0,
             "independently reintegrated rotating reversal")
        counts["rotating_reversals_verified"] += 1
        intervals = {pair: [] for pair in pairs}
        for proof in row["cover"]:
            names = tuple(proof["pair"])
            lot = tuple(map(Q, proof["common"]))
            need(names in intervals and domain[0] <= lot[0] < lot[1] <= domain[1]
                 and gap(proof, names, lot, (ZERO, ZERO), False) == Q(proof["lower_gap"]) > 0,
                 "independently reintegrated ordinary order on the stationary interval")
            intervals[names].append(lot)
            counts["stationary_intervals_verified"] += 1
        for proof in row["unresolved"]:
            names = tuple(proof["pair"])
            lot = tuple(map(Q, proof["common"]))
            need(names in intervals and domain[0] <= lot[0] < lot[1] <= domain[1], "retained unresolved interval")
            intervals[names].append(lot)
            counts["stationary_intervals_unresolved"] += 1
        for segments in intervals.values():
            previous = domain[0]
            for a, b in sorted(segments):
                need(a == previous, "stationary intervals partition the common rigidity domain")
                previous = b
            need(previous == domain[1], "stationary cover reaches the full upper endpoint")
    return {"status": "PASS" if counts["stationary_intervals_unresolved"] == 0 else "INCOMPLETE", **counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--result-sha256")
    args = parser.parse_args()
    bound, saved = load()
    freeze_path = HERE / "freeze.json"
    freeze = {"study": IDENTITY, "parent_study_sha256": PARENT_STUDY, "evaluator_freeze_sha256": DIRECT_FREEZE,
              "files_sha256": {name: digest(HERE / name) for name in ("README.md", "control.py")}}
    if args.action == "seal":
        claim(freeze_path, freeze)
        print(digest(freeze_path))
        return
    need(digest(freeze_path) == args.freeze_sha256 and read(freeze_path) == freeze, "pinned stationary protocol")
    outcome = HERE / "result.json"
    if args.action == "capture":
        claim(HERE / "first-attempt.json", {"study": IDENTITY, "freeze_sha256": args.freeze_sha256})
        claim(outcome, capture(bound, saved, args.freeze_sha256))
        print(digest(outcome))
        return
    result = read(outcome)
    need(digest(outcome) == args.result_sha256 and result["freeze_sha256"] == args.freeze_sha256
         and result["study"] == IDENTITY and result["parent_study_sha256"] == PARENT_STUDY, "pinned control outcome")
    sys.stdout.buffer.write(encode(audit(bound, saved, result) | {"result_sha256": args.result_sha256}))


if __name__ == "__main__":
    main()
