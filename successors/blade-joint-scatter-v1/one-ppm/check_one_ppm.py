"""Prove the intermediate 1 ppm joint allowance on the inherited cover."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
METHOD = HERE.parent
sys.path.insert(0, str(METHOD))
from audit_joint import check_cover, margin, pi_control
from run_joint import FREEZE, admit, bind, digest, encode, need

PIN = "eebe2e40984f1f32a61906e22b1e7c8959b3c1a089531223ea5a517a5ee24cbf"


def evaluate():
    (plan, (_, geometry, models, steady, root), previous), freeze = bind()
    admit(freeze, PIN)
    nominal = Q(28)
    length = geometry["span_m"]
    rigidity = geometry["flap_rigidity_N_m2"]
    alpha = nominal * length / rigidity
    physical = next(r for r in root["cases"] if Q(r["alpha"]) == alpha)
    inherited = next(r for r in previous["rows"] if Q(r["root_stiffness_N_m_per_rad"]) == nominal)
    lot = tuple(map(Q, plan["common_rigidity_factor"]))
    rpm = tuple(map(Q, plan["speed_range_rpm"]))
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    eta = geometry["root_m"] / length
    scale = rigidity / (geometry["structural_line_density_kg_m"] * length**4)
    bending = Q(2000, plan["fraction_scale"])
    scatter = Q(1, plan["fraction_scale"])
    need(2000 in plan["differential_rigidity_ppm"] and (lot, rpm) == ((Q(9, 10), Q(11, 10)), (0, 3000)),
         "same continuous domain and registered bending band")
    counts = Counter()
    boxes = defaultdict(list)
    gaps = []
    for row in inherited["ordered_cover"]:
        names = tuple(row["pair"])
        bounds = tuple(map(Q, row["common"])), tuple(map(Q, row["rpm"]))
        value = margin(models, row["trials"], names, *bounds, (1 + bending, 1 - bending),
                       (alpha * (1 + scatter), alpha * (1 - scatter)), physical["stationary"], eta, scale, pi, counts)
        boxes[names].append(bounds)
        gaps.append(value)
    need(set(boxes) == set(pairwise(steady["profiles"])) and all(x > 0 for x in gaps),
         "both inherited modal orderings remain strict on every rectangle")
    for cover in boxes.values():
        check_cover(cover, lot, rpm)
    return {"status": "PASS", "study": "ae03/blade-joint-one-ppm/1.0.0",
            "joint_scatter_method_sha256": digest(FREEZE), "parent_trial_cover_study_sha256": freeze["parent_study_sha256"],
            "nominal_stiffness_N_m_per_rad": nominal, "differential_rigidity_ppm": 2000, "certified_joint_scatter_ppm": 1,
            "common_rigidity_factor": lot, "speed_range_rpm": rpm, "rectangles_verified": len(gaps),
            "minimum_normalized_squared_frequency_gap": min(gaps), "counts": dict(counts),
            "method_sha256": {name: digest(HERE / name) for name in ("README.md", "check_one_ppm.py")}}


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(evaluate()))
