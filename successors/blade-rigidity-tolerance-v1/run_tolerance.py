"""Seal and replay the continuum rigidity tolerance bracket."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise
import json
from pathlib import Path
import sys

from tolerance import margin, refine_bracket


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SPIN = HERE.with_name("blade-balanced-spin-v1")
RECEIPT = OWNER / "docs/results/2026/11-27/blade-balanced-spin-verification.json"
METHOD = ("README.md", "protocol.json", "tolerance.py", "run_tolerance.py",
          "audit_tolerance.py", "tests/test_tolerance.py")

sys.path.insert(0, str(SPIN))
import run as spin
from run import claim, digest, encode, need, read
from certificate import basis, curvature_trial, exact_trial, k_interval, projected_matrices
sys.path.pop(0)


def bind(plan):
    need(digest(RECEIPT) == plan["spin_receipt_sha256"], "pinned steady-spin evidence")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS", "accepted steady-spin provenance")
    spin.check_pins(receipt["files_sha256"])
    parent = read(SPIN / "protocol.json")
    steady_pin = receipt["files_sha256"][str(spin.STUDY.relative_to(OWNER))]
    steady = spin.replay_input(parent, receipt["freeze_sha256"], steady_pin)
    need(plan["speed_range_rpm"] == [parent["band_rpm_edges"][0], parent["band_rpm_edges"][-1]],
         "same continuous common-speed range")
    return parent, steady


def manifest(plan):
    return {"study": plan["study"], "before_first_rigidity_bracket": True,
            "spin_receipt_sha256": plan["spin_receipt_sha256"],
            "files_sha256": {f: digest(HERE / f) for f in METHOD}}


def check_freeze(plan, pin):
    stored = HERE / "freeze.json"
    need(digest(stored) == pin and read(stored) == manifest(plan), "external pin and exact method")


def inherited(row):
    return {**{name: Q(row[name]) for name in ("bending", "geometric", "mass")},
            **{name: list(map(Q, row[name])) for name in ("curvature", "residual_squared")}}


def solve(plan, parent, steady, pin):
    source, models = spin.inputs(parent)
    factor = source["flap_rigidity_N_m2"] / (source["structural_line_density_kg_m"] * source["span_m"]**4)
    pi = list(map(Q, parent["pi_enclosure"]))
    pairs = list(pairwise(parent["profiles"]))
    betas = {name: model["second_inverse_upper"] for name, model in models.items()}
    degree = parent["band_curvature_degree"]
    spectral = spin.trial_library(parent["trial_library"])
    polynomials = basis(degree)
    matrices = {name: projected_matrices(polynomials, model["cells"], spectral.multiply)
                for name, model in models.items()}
    units = plan["fraction_scale"]
    point_roles = [p for p in steady["points"] if p["degree"] == degree]
    band_roles = [b for b in steady["bands"] if not b["split"]]
    search = []

    def bounds(left, right):
        return k_interval(left, right, pi, factor)

    def new_trial(name, alpha, target):
        g = curvature_trial(parent, spectral, polynomials, matrices[name], degree, target / alpha)
        return exact_trial(models[name]["cells"], g, spectral.multiply)

    def witness(a, b, scales, rows, rpm):
        # Reverse the comparison at the same speed and unchanged rigidity corners.
        reversed_margin = margin(rows[1], rows[0], scales[::-1], betas[a], bounds(rpm, rpm))
        if reversed_margin is not None and reversed_margin > 0:
            return {"pair": [a, b], "rpm": rpm, "lower_reversed_gap": reversed_margin,
                    "curvatures": [row["curvature"] for row in rows]}
        return None

    @cache
    def evaluate(ppm):
        gap = Q(ppm, units)
        scales = 1 + gap, 1 - gap
        for point in point_roles:
            for a, b in pairs:
                rows = [inherited(point["profiles"][name]) for name in (a, b)]
                reverse = witness(a, b, scales, rows, Q(point["rpm"][0]))
                if reverse is not None:
                    return "reversed", reverse

        def visit(a, b, left, right, depth, rows=None):
            span = bounds(left, right)
            middle = (left + right) / 2
            if rows is None:
                target = sum(bounds(middle, middle)) / 2
                rows = [new_trial(name, alpha, target) for name, alpha in zip((a, b), scales, strict=True)]
            lower = margin(rows[0], rows[1], scales, betas[b], span)
            record = {"pair": [a, b], "rpm": [left, right], "lower_ordered_gap": lower,
                      "curvatures": [row["curvature"] for row in rows], "refinement_depth": depth}
            if lower is not None and lower > 0:
                return "ordered", [record]
            for rpm in (left, middle, right):
                reverse = witness(a, b, scales, rows, rpm)
                if reverse is not None:
                    return "reversed", reverse
            if depth == plan["maximum_band_refinement_depth"]:
                return "unresolved", record
            first, lower_rows = visit(a, b, left, middle, depth + 1)
            if first == "reversed":
                return first, lower_rows
            second, upper_rows = visit(a, b, middle, right, depth + 1)
            if second == "reversed":
                return second, upper_rows
            if first == second == "ordered":
                return "ordered", lower_rows + upper_rows
            return ("unresolved", lower_rows) if first == "unresolved" else ("unresolved", upper_rows)

        coverage, unresolved = [], None
        for a, b in pairs:
            for band in band_roles:
                left, right = map(Q, band["rpm"])
                rows = [inherited(band["profiles"][name]) for name in (a, b)]
                status, detail = visit(a, b, left, right, 0, rows)
                if status == "reversed":
                    return status, detail
                if status == "unresolved":
                    unresolved = detail
                else:
                    coverage.extend(detail)
        return ("unresolved", unresolved) if unresolved is not None else ("ordered", coverage)

    def probe(ppm):
        status, details = evaluate(ppm)
        event = {"ppm": ppm, "status": status}
        if status == "unresolved":
            event["blocking_span_rpm"] = details["rpm"]
            event["blocking_pair"] = details["pair"]
        search.append(event)
        return status

    lo, hi = refine_bracket(probe, plan["witness_search_ceiling_ppm"])
    return {"study": plan["study"], "freeze_sha256": pin, "speed_range_rpm": plan["speed_range_rpm"],
            "order": parent["profiles"], "fraction_scale": units, "frequency_squared_factor_rad2_per_s2": factor,
            "tolerance_ppm": [lo, hi], "all_speed_lower_cover": evaluate(lo)[1],
            "upper_reversal_witness": evaluate(hi)[1], "search": search}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    parent, steady = bind(plan)
    folder = HERE / "results"
    if args.action == "seal":
        need(not folder.exists(), "unattempted version")
        claim(HERE / "freeze.json", manifest(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    check_freeze(plan, pin)
    first = {"study": plan["study"], "freeze_sha256": pin, "exclusive": True}
    marker, study = folder / "first-attempt.json", folder / "study.json"
    if args.action == "capture":
        folder.mkdir()
        claim(marker, first)
        claim(study, solve(plan, parent, steady, pin))
    else:
        need(marker.read_bytes() == encode(first), "original first attempt")
        need(study.read_bytes() == encode(solve(plan, parent, steady, pin)), "exact replay")
    print(json.dumps({"status": "PASS", "study_sha256": digest(study)}))


if __name__ == "__main__":
    main()
