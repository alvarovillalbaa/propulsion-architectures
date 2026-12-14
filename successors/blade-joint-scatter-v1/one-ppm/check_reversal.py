"""Reintegrate a 2 ppm stationary reversal for the 28 N·m/rad spring."""

from collections import Counter
from fractions import Fraction as Q
import sys

from check_one_ppm import FREEZE, HERE, PIN, admit, bind, digest, encode, margin, need, pi_control
from run_joint import JointStudy, adverse, shared


def evaluate():
    (plan, inputs, _), freeze = bind()
    admit(freeze, PIN)
    _, geometry, models, steady, _ = inputs
    nominal = Q(28)
    length = geometry["span_m"]
    rigidity = geometry["flap_rigidity_N_m2"]
    alpha = nominal * length / rigidity
    case = next(case for case in shared.spring_cases(inputs) if case.alpha == alpha)
    fraction = plan["fraction_scale"]
    bending, joint = Q(2000, fraction), Q(2, fraction)
    rigidity_scales, springs = adverse(alpha, bending, joint)
    proof = JointStudy(plan, case).point(rigidity_scales, springs)
    need(proof is not None and proof["rpm"] == 0, "attained stationary reversal")
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    eta = geometry["root_m"] / length
    factor = rigidity / (geometry["structural_line_density_kg_m"] * length**4)
    counts = Counter()
    gap = margin(models, proof["trials"][::-1], proof["pair"][::-1], (proof["common"],) * 2, (Q(0),) * 2,
                 rigidity_scales[::-1], springs[::-1], case.case["stationary"], eta, factor, pi, counts)
    need(gap == proof["lower_gap"] > 0, "independent strictly positive reverse gap")
    return {"status": "PASS", "study": "ae03/blade-joint-two-ppm-reversal/1.0.0",
            "joint_scatter_method_sha256": digest(FREEZE), "parent_trial_cover_study_sha256": freeze["parent_study_sha256"],
            "nominal_stiffness_N_m_per_rad": nominal, "differential_rigidity_ppm": 2000, "strict_reversal_joint_scatter_ppm": 2,
            "witness": proof, "audit": dict(counts), "source_sha256": digest(HERE / "check_reversal.py")}


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(evaluate()))
