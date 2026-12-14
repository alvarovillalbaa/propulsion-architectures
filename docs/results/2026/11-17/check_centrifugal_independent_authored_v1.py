"""One in-memory authored FE/reference integration and payload-forgery checks.

No registered matrix, NASA card or ancestor solver is read. The independent
checker itself imports no primary code; this external harness obtains one
authored primary result and passes only its data to the independent auditor.
"""

import argparse
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
STAGE = ROOT/"successors/centrifugal-stiffening-v1"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def load(name, path, expected):
    if sha(path) != expected:
        raise ValueError("authored harness source-pin mismatch: "+path.name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def authored_inputs():
    card = {"schema": "ae03-centrifugal-stiffening-card/1.0.0",
        "geometry": {"root_radius_m": ".04", "span_m": ".3", "chord_m": ".03", "thickness_m": ".003"},
        "material": {"density_kg_m3": "2700", "youngs_modulus_Pa": "70000000000", "temperature_K": "290",
            "provenance": "Authored isotropic numerical integration fixture, not a measured specimen or the registered NASA parameter card.",
            "qualified_allowable_Pa": None},
        "criteria": {"min_slenderness": "5", "max_slope_rad": ".1", "max_deflection_span_fraction": ".05", "max_normal_strain": ".01"}}
    case = {"case_id": "authored-independent-integration-rpm1200", "load_shape": "uniform", "total_force_N": "1", "rpm": "1200"}
    protocol = {"discrete_energy_relative_gate": "1e-35",
        "primary_residual_gates": {key: "1e-35" for key in ("free_dof_residual_over_force_scale",
            "force_reaction_residual_over_F", "moment_balance_residual_over_FL")},
        "finest_mesh_scaled_comparison_gates": {"displacement": "1e-6", "slope": "1e-6",
            "root_reaction_moment": "1e-6", "curvature": "1e-3", "energy": "1e-6"}}
    return card, case, protocol


def run(expected_primary, expected_independent):
    primary_path, independent_path = STAGE/"mechanics.py", STAGE/"independent_check.py"
    primary = load("authored_centrifugal_primary", primary_path, expected_primary)
    independent = load("authored_centrifugal_independent", independent_path, expected_independent)
    card, case, protocol = authored_inputs()
    # Exactly one nonregistered solve by each numerical method. Payloads never
    # leave memory; all seven forgeries reuse these already-computed objects.
    result = primary.solve(deepcopy(card), deepcopy(case), 64)
    ref = independent.reference(deepcopy(card), deepcopy(case))
    if ref["status"] != "certified_reference":
        raise AssertionError("authored independent reference unresolved")
    audit = independent.Audit()
    checked = independent.check_result(card, case, result, 64, ref, protocol, audit, expected_source=expected_primary)
    mutations = {
        "truncated_nodes": lambda value: value["nodes"].pop(),
        "missing_element": lambda value: value["element_fields"].pop(),
        "wrong_case_identity": lambda value: value.update(case_id="authored-wrong-physical-case"),
        "wrong_primary_source": lambda value: value.update(source_sha256="0"*64),
        "bending_energy": lambda value: value.update(bending_energy_J="0"),
        "surface_stress": lambda value: value["element_fields"][0]["normal_stress_candidates"][0].update(normal_stress_Pa="1"),
        "domain_measure": lambda value: value["domain_measures"].update(max_abs_slope_rad="0"),
        "domain_flag": lambda value: value["domain_checks"].update(small_slope=not value["domain_checks"]["small_slope"]),
    }
    denials = {}
    for label, mutate in mutations.items():
        changed = json.loads(json.dumps(result, allow_nan=False))
        mutate(changed)
        negative = independent.Audit()
        try:
            independent.check_result(card, case, changed, 64, ref, protocol, negative, expected_source=expected_primary)
        except (AssertionError, ValueError) as exc:
            denials[label] = {"class": type(exc).__name__, "reason": str(exc), "comparisons_before_refusal": negative.comparisons}
        else:
            raise AssertionError("authored coherent JSON forgery accepted: "+label)
    if sha(primary_path) != expected_primary or sha(independent_path) != expected_independent:
        raise AssertionError("reviewed sources changed during authored integration")
    return {"schema": "ae03-centrifugal-independent-authored/1.0.0", "status": "AUTHORED_ONLY_PASS",
        "primary_sha256": expected_primary, "independent_sha256": expected_independent,
        "harness_sha256": sha(Path(__file__)), "card_sha256": digest(card), "case_sha256": digest(case),
        "primary_payload_sha256": digest(result), "reference_payload_sha256": digest(ref),
        "authored_primary_solves": 1, "authored_reference_solves": 1, "primary_elements": 64,
        "positive_comparisons": audit.comparisons, "profile_audit": checked,
        "reference_terms": ref["terms"], "reference_max_error_bound": ref["normalized_max_error_bound"],
        "forgery_denials": denials, "sources_unchanged": True, "registered_matrix_read": False,
        "registered_cases_solved": 0, "raw_payload_written": False,
        "limits": "Only authored numerical integration and metadata/numeric negative probes; no registered main outcomes, new measurements, source export or physical-validation claim."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-primary-sha256", required=True)
    parser.add_argument("--expected-independent-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.expected_primary_sha256, args.expected_independent_sha256), sort_keys=True))


if __name__ == "__main__":
    main()
