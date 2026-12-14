"""Seal, capture and replay the steady-spin continuum comparison."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
from itertools import pairwise
import json
from pathlib import Path

from certificate import (
    band_defect, basis, curvature_trial, density_and_tension, exact_trial, frequency_bounds,
    k_interval, pair_orders, power_moments, projected_matrices,
)


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
FREEZE = HERE / "freeze.json"
ATTEMPT = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"
METHOD = ("README.md", "protocol.json", "run.py", "certificate.py", "audit.py", "tests/test_spin.py")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes(), parse_float=Q)


def encode(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def claim(path, record):
    with path.open("xb") as output:
        output.write(encode(record))


def check_pins(pins):
    for name, pin in pins.items():
        need(digest(OWNER / name) == pin, f"input pin {name}")


def bindings(plan):
    initial = {plan[key]: plan[key + "_sha256"] for key in ("parent_receipt", "beam_fixture", "trial_library")}
    check_pins(initial)
    receipt = read(OWNER / plan["parent_receipt"])
    need(receipt["status"] == "PASS", "parent receipt status")
    first = receipt["files_sha256"]
    check_pins(first)
    frozen_path = OWNER / plan["parent_freeze"]
    frozen = read(frozen_path)
    need(first[plan["parent_freeze"]] == receipt["freeze_sha256"], "parent freeze identity")
    files = {str((frozen_path.parent / name).relative_to(OWNER)): pin
             for name, pin in frozen["files_sha256"].items()}
    pins = initial | first | files | frozen["owner_inputs_sha256"]
    check_pins(pins)
    return pins


def freeze_record(plan):
    return {"study": plan["study"], "before_first_steady_spin_calculation": True,
            "files_sha256": {name: digest(HERE / name) for name in METHOD},
            "owner_inputs_sha256": bindings(plan)}


def verify_freeze(plan, freeze_pin):
    need(digest(FREEZE) == freeze_pin, "freeze pin")
    need(read(FREEZE) == freeze_record(plan), "frozen method and inputs")


def inputs(plan):
    parent = read(OWNER / plan["parent_result"])
    beam = read(OWNER / plan["beam_fixture"])
    need(beam["rpm"] == plan["primary_fixture_rpm"], "fixture spin")
    source = {key: Q(parent["source"][key]) for key in
              ("flap_rigidity_N_m2", "root_m", "span_m", "structural_line_density_kg_m",
               "relative_trim_line_density_cap")}
    source["fixture_rpm"] = int(beam["rpm"])
    eta = source["root_m"] / source["span_m"]
    models = {}
    for case in parent["cases"]:
        profile = [tuple(map(Q, band)) for band in case["relative_line_density_pieces"]]
        cells = density_and_tension(profile, eta)
        moments, _ = power_moments(cells, 3)
        need(moments[:3] == [Q(6, 5), Q(3, 5), Q(2, 5)], "exact inherited moment match")
        need(profile[0][0] == 0 and profile[-1][1] == 1 and
             all(a < b and 1 <= m <= 1 + source["relative_trim_line_density_cap"] for a, b, m in profile) and
             all(b == c for (_, b, _), (c, _, _) in pairwise(profile)), "admissible mass profile")
        anchor = Q(case["stationary"][-1]["ritz_lower"])
        beta = moments[3] / 3 - anchor
        need(beta > 0 and anchor > beta, "stationary spectral separation")
        models[case["profile"]] = {"cells": cells, "second_inverse_upper": beta}
    need(set(models) == set(plan["profiles"]), "all matched profiles")
    return source, models


def trial_library(path):
    spec = importlib.util.spec_from_file_location("spin_trial_library", OWNER / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def solve(plan, freeze_pin):
    source, models = inputs(plan)
    factor = source["flap_rigidity_N_m2"] / (source["structural_line_density_kg_m"] * source["span_m"]**4)
    pi = list(map(Q, plan["pi_enclosure"]))
    profiles = plan["profiles"]
    spectral = trial_library(plan["trial_library"])
    polynomials = basis(max(*plan["point_curvature_degrees"], plan["band_curvature_degree"]))
    matrices = {name: projected_matrices(polynomials, models[name]["cells"], spectral.multiply) for name in profiles}

    def evaluate(lo, hi, degree):
        bounds = k_interval(lo, hi, pi, factor)
        k_trial = sum(bounds) / 2
        proofs = {}
        for name in profiles:
            g = curvature_trial(plan, spectral, polynomials, matrices[name], degree, k_trial)
            row = exact_trial(models[name]["cells"], g, spectral.multiply)
            row["uniform_squared_defect"] = band_defect(row, bounds, models[name]["second_inverse_upper"])
            proofs[name] = row
        return {"degree": degree, "rpm": [lo, hi], "kappa": bounds, "profiles": proofs,
                "pair_orders": pair_orders(proofs, bounds, profiles)}

    points = []
    scale = plan["display_units_per_hz"]
    for rpm in plan["point_rpm"]:
        for degree in plan["point_curvature_degrees"]:
            point = evaluate(Q(rpm), Q(rpm), degree)
            for row in point["profiles"].values():
                row["frequency_hz_display_units"] = frequency_bounds(row, point["kappa"], scale, pi, factor)
            points.append(point)

    bands = []

    def visit(lo, hi, depth):
        record = evaluate(lo, hi, plan["band_curvature_degree"])
        split = depth < plan["max_band_bisection_depth"] and any(row["slower"] is None for row in record["pair_orders"])
        record.update(depth=depth, split=split)
        bands.append(record)
        if split:
            mid = (lo + hi) / 2
            visit(lo, mid, depth + 1)
            visit(mid, hi, depth + 1)

    for lo, hi in pairwise(map(Q, plan["band_rpm_edges"])):
        visit(lo, hi, 0)
    return {"study": plan["study"], "freeze_sha256": freeze_pin, "source": source,
            "display_units_per_hz": scale, "points": points, "bands": bands,
            "second_inverse_upper": {name: models[name]["second_inverse_upper"] for name in profiles}}


def attempt_record(plan, freeze_pin):
    return {"study": plan["study"], "freeze_sha256": freeze_pin, "status": "first_capture_claimed"}


def replay_input(plan, freeze_pin, study_pin):
    verify_freeze(plan, freeze_pin)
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
        verify_freeze(plan, args.freeze_sha256)
        need(not STUDY.exists(), "study version already captured")
        ATTEMPT.parent.mkdir(exist_ok=True)
        claim(ATTEMPT, attempt_record(plan, args.freeze_sha256))
        claim(STUDY, solve(plan, args.freeze_sha256))
        print(digest(STUDY))
    else:
        replay_input(plan, args.freeze_sha256, args.study_sha256)
        need(STUDY.read_bytes() == encode(solve(plan, args.freeze_sha256)), "byte-identical replay")
        print(args.study_sha256)


if __name__ == "__main__":
    main()
