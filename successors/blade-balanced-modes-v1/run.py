"""Seal, capture or replay the balanced blade mode comparison."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path

from modes import certificate, frequency_display, moments, spin_prefix


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
FREEZE = HERE / "freeze.json"
ATTEMPT = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"
METHOD = ("README.md", "protocol.json", "modes.py", "run.py", "audit.py", "tests/test_modes.py")


def need(condition, label):
    if not condition:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes(), parse_float=Q)


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def claim(path, value):
    with path.open("xb") as stream:
        stream.write(encode(value))


def binding(plan):
    receipt_path = OWNER / plan["parent_receipt"]
    need(digest(receipt_path) == plan["parent_receipt_sha256"], "parent receipt pin")
    receipt = read(receipt_path)
    need(receipt["status"] == "PASS", "parent receipt state")
    pins = receipt["files_sha256"] | {
        plan["parent_receipt"]: plan["parent_receipt_sha256"],
        plan["beam_fixture"]: receipt["source"]["spanwise_fixture_sha256"],
    }
    for name, pin in pins.items():
        need(digest(OWNER / name) == pin, f"input pin {name}")
    return pins


def freeze_record(plan):
    return {"study": plan["study"], "before_first_modal_calculation": True,
            "files_sha256": {name: digest(HERE / name) for name in METHOD},
            "owner_inputs_sha256": binding(plan)}


def verified(plan, freeze_pin):
    need(digest(FREEZE) == freeze_pin, "freeze pin")
    need(read(FREEZE) == freeze_record(plan), "sealed method and inputs")


def inputs(plan):
    parent = read(OWNER / plan["parent_study"])
    selected, = [row for row in parent["rows"]
                 if all(row[key] == value for key, value in plan["profile_selector"].items())]
    level, witness = max(enumerate(selected["levels"]), key=lambda item: Q(item[1]["attained"]))
    knots = list(map(Q, witness["breakpoints"]))
    densities = list(map(Q, witness["density_fraction_of_cap"]))
    need(knots[0] == 0 and knots[-1] == 1 and all(a < b for a, b in pairwise(knots)), "span partition")
    need(len(densities) == len(knots) - 1 and all(0 <= w <= 1 for w in densities), "density cap")

    beam = read(OWNER / plan["beam_fixture"])
    section, = beam["segments"]
    material, = beam["materials"]
    need(material["kind"] == "authored_isotropic_sensitivity" and
         material["material_id"] == section["material_id"], "authored structural stock")
    root = section["r_inner_m"]
    span = section["r_outer_m"] - root
    mu = material["density_kg_m3"] * section["chord_m"] * section["thickness_m"]
    ei = material["youngs_modulus_Pa"] * section["chord_m"] * section["thickness_m"]**3 / 12
    source = parent["source"]
    cap = 2 * Q(source["fixed_nonstructural_mass_kg"]) / Q(source["structural_mass_kg"])
    need(Q(source["root_m"]) == root and Q(source["span_m"]) == span and
         Q(source["structural_mass_kg"]) == mu * span and cap > 0, "parent geometry and trim mass")
    profile_weights = {"outboard_force_witness": densities, "complement": [1 - w for w in densities]}
    profiles = {name: [(a, b, 1 + cap * w) for (a, b), w in zip(pairwise(knots), weights, strict=True)]
                for name, weights in profile_weights.items()}
    profiles["uniform"] = [(Q(0), Q(1), 1 + cap / 2)]
    return {"witness_zero_based_level": level, "root_m": root, "span_m": span,
            "structural_line_density_kg_m": mu, "flap_rigidity_N_m2": ei,
            "relative_trim_line_density_cap": cap}, profiles


def compare(plan, freeze_pin):
    source, profiles = inputs(plan)
    root_ratio = source["root_m"] / source["span_m"]
    frequency_factor = source["flap_rigidity_N_m2"] / (source["structural_line_density_kg_m"] * source["span_m"]**4)
    scale = plan["display_scale"]
    pi = list(map(Q, plan["pi_enclosure"]))
    cases = []
    for name in plan["profiles"]:
        profile = profiles[name]
        mass = moments(profile)
        expected = [((1 + source["relative_trim_line_density_cap"] / 2) / (k + 1)) for k in range(3)]
        need(mass[:3] == expected, "exact mass, centroid and polar inertia")
        stationary = []
        for n in plan["curvature_cells"]:
            bounds = certificate(profile, n, plan["power_iterations"], plan["trial_integer_scale"])
            bounds["frequency_hz_display_units"] = frequency_display(
                *bounds["inverse_frequency_squared"], scale, pi, frequency_factor)
            stationary.append(bounds)
        cases.append({"profile": name, "relative_line_density_pieces": profile,
                      "normalized_mass_moments": mass[:3],
                      "geometric_stiffness_trace": (root_ratio * mass[2] + mass[3]) / 2,
                      "stationary": stationary})
    ordered = sorted(cases, key=lambda case: case["stationary"][-1]["ritz_lower"], reverse=True)
    return {"study": plan["study"], "freeze_sha256": freeze_pin, "source": source,
            "display_units_per_hz_or_rpm": scale, "cases": cases,
            "separations": [spin_prefix(slow, fast, scale, pi, frequency_factor) for slow, fast in pairwise(ordered)]}


def attempt_record(plan, freeze_pin):
    return {"study": plan["study"], "freeze_sha256": freeze_pin, "status": "first_capture_claimed"}


def replay_input(plan, freeze_pin, study_pin):
    verified(plan, freeze_pin)
    need(ATTEMPT.read_bytes() == encode(attempt_record(plan, freeze_pin)), "first attempt")
    need(digest(STUDY) == study_pin, "study pin")
    return read(STUDY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    if args.action == "seal":
        need(not ATTEMPT.exists() and not STUDY.exists(), "study version already attempted")
        claim(FREEZE, freeze_record(plan))
        print(digest(FREEZE))
    elif args.action == "capture":
        verified(plan, args.freeze_sha256)
        need(not STUDY.exists(), "study version already captured")
        ATTEMPT.parent.mkdir(exist_ok=True)
        claim(ATTEMPT, attempt_record(plan, args.freeze_sha256))
        claim(STUDY, compare(plan, args.freeze_sha256))
        print(digest(STUDY))
    else:
        replay_input(plan, args.freeze_sha256, args.study_sha256)
        need(STUDY.read_bytes() == encode(compare(plan, args.freeze_sha256)), "byte-identical replay")
        print(args.study_sha256)


if __name__ == "__main__":
    main()
