"""Exclusive source-sealed static-stiffening study; self-tests use mocks only."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import platform
import re
import sys
import tempfile
import types
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
STUDY_ID = "AE03-centrifugal-stiffening-v1"
SCHEMA = "ae03-centrifugal-stiffening-study/1.0.0"
MODEL_FILE = "mechanics.py"
MANDATORY = (MODEL_FILE, "tests/test_mechanics.py", "independent_check.py", "study.py", "card.json",
             "matrix.json", "protocol.json", "source-contract.json", "reference.md", "README.md")
MESHES = (16, 32, 64)
SHAPES = ("uniform", "outward_triangular")
RPMS = ("0", "1500", "3000")
TARGET_BYTES = 2 * 1024 * 1024
ABSOLUTE_BYTES = 4 * 1024 * 1024
RESULT_PATH = HERE / "results/study.json"
FAILURE_PATH = HERE / "results/capture-failure.json"
CLAIM_PATH = HERE / "results/capture-claim.json"
LOADED_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _pairs(rows):
    answer = {}
    for key, value in rows:
        require(key not in answer, "duplicate JSON key: " + key)
        answer[key] = value
    return answer


def strict_json(raw):
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=_pairs, parse_constant=constant)


def number(value):
    require(isinstance(value, str) and re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", value),
            "finite decimal string required")
    return Fraction(value)


def ratio(value):
    value = Fraction(value)
    return {"numerator": str(value.numerator), "denominator": str(value.denominator)}


def confined_file(root, name, maximum=16 * 1024 * 1024):
    require(isinstance(name, str) and name and "\\" not in name, "relative file required")
    relative = Path(name)
    require(not relative.is_absolute() and all(p not in {".", ".."} for p in relative.parts), "file escapes explicit source root")
    current = root
    for part in relative.parts:
        current = current / part
        require(not current.is_symlink(), "symlink source path refused: " + name)
    require(current.is_file() and current.resolve().is_relative_to(root.resolve()), "confined regular file required: " + name)
    require(current.stat().st_size <= maximum, "file exceeds bounded input budget: " + name)
    return current.read_bytes()


def verify_freeze(expected):
    require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected), "external raw freeze SHA256 required")
    raw = confined_file(HERE, "freeze.json")
    require(sha(raw) == expected, "external freeze digest differs")
    freeze = strict_json(raw)
    require(freeze.get("study_id") == STUDY_ID and set(freeze.get("files", {})) == set(MANDATORY),
            "exact ten-file source freeze required")
    verified = {}
    for name, digest in freeze["files"].items():
        raw = confined_file(HERE, name)
        require(sha(raw) == digest, "frozen source/input drift: " + name)
        verified[name] = raw
    require(sha(verified["study.py"]) == LOADED_SHA256, "loaded study source drift")
    return freeze["files"], verified


def source_inputs(source_root, contract, card_raw):
    """Only read ancestor JSON and byte pins; never execute ancestor code."""
    root = Path(source_root)
    require(root.is_dir() and not root.is_symlink(), "explicit regular source repository root required")
    root = root.resolve()
    require(contract.get("schema") == "ae03-centrifugal-source-contract/1.0.0"
            and contract.get("study_id") == STUDY_ID and contract.get("control_authority") == "none", "source contract differs")
    require(contract.get("card_sha256") == sha(card_raw), "source-contract/card raw binding differs")
    pins = contract.get("parent_files_sha256")
    require(isinstance(pins, dict) and len(pins) == 15, "complete fifteen-file parent closure required")
    verified, total = {}, 0
    for name, digest in sorted(pins.items()):
        require(isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest), "invalid parent raw SHA256")
        raw = confined_file(root, name)
        total += len(raw)
        require(total <= 32 * 1024 * 1024, "parent closure exceeds byte budget")
        require(sha(raw) == digest, "parent raw digest differs: " + name)
        verified[name] = raw
    parent_stage = "successors/spanwise-blade-v1"
    freeze_path, study_path = parent_stage + "/freeze.json", parent_stage + "/results/diagnostic.json"
    require(contract.get("parent_stage") == parent_stage and contract.get("parent_freeze_path") == freeze_path
            and contract.get("parent_study_path") == study_path, "parent role/path differs")
    require(freeze_path in verified and study_path in verified, "parent freeze and diagnostic pins required")
    freeze, diagnostic = strict_json(verified[freeze_path]), strict_json(verified[study_path])
    expected = {**freeze["source_sha256"], freeze_path: pins[freeze_path], study_path: pins[study_path]}
    require(len(freeze["source_sha256"]) == 13 and expected == pins, "parent closure disagrees with source freeze")
    require(diagnostic.get("freeze_sha256") == pins[freeze_path], "parent diagnostic/freeze binding differs")
    rows = diagnostic.get("rows")
    require(isinstance(rows, list) and len({r["case"] for r in rows}) == len(rows), "unique parent case rows required")
    lookup = {r["case"]: r for r in rows}
    row_pins = contract.get("source_parent_case_sha256")
    require(isinstance(row_pins, dict) and set(row_pins) == {"nasa_uniform", "nasa_triangular"}, "two complete parent row pins required")
    require(all(name in lookup and sha(canonical(lookup[name])) == digest for name, digest in row_pins.items()),
            "parent full-row digest differs")
    material_row = lookup[contract["material_row_case"]]
    material = material_row["result"]["materials"][0]
    require(sha(canonical(material)) == contract["material_canonical_sha256"], "ancestor material canonical digest differs")
    card = strict_json(card_raw)
    for key in ("density_kg_m3", "youngs_modulus_Pa"):
        require(card["material"][key] == str(material[key]), "material is not the recorded ancestor decimal rendering: " + key)
    require(card["material"]["temperature_K"] == str(material_row["input"]["material_temperature_K"])
            and card["material"]["qualified_allowable_Pa"] is None
            and material["qualified_allowable_stress_Pa"] is None, "material applicability/allowable differs")
    for name in row_pins:
        parent = lookup[name]
        segments = parent["input"]["segments"]
        require(len(segments) == 1, "matched single-section ancestor required")
        segment = segments[0]
        require(number(card["geometry"]["root_radius_m"]) == Fraction(str(segment["r_inner_m"]))
                and number(card["geometry"]["span_m"]) == Fraction(str(segment["r_outer_m"])) - Fraction(str(segment["r_inner_m"]))
                and number(card["geometry"]["chord_m"]) == Fraction(str(segment["chord_m"]))
                and number(card["geometry"]["thickness_m"]) == Fraction(str(segment["thickness_m"])), "matched ancestor geometry differs")
    return {name: lookup[name] for name in row_pins}


def matrix_shape(card_raw, contract_raw, matrix, protocol):
    require(matrix.get("schema") == "ae03-centrifugal-stiffening-matrix/1.0.0"
            and protocol.get("schema") == "ae03-centrifugal-stiffening-protocol/1.0.0"
            and matrix.get("study_id") == protocol.get("study_id") == STUDY_ID, "study identity differs")
    require(matrix.get("card_sha256") == protocol.get("card_sha256") == sha(card_raw)
            and matrix.get("source_contract_sha256") == protocol.get("source_contract_sha256") == sha(contract_raw),
            "matrix/protocol input raw binding differs")
    require(matrix.get("elements") == list(MESHES) and matrix.get("scheduled_cases") == 6
            and matrix.get("scheduled_primary_solves") == 18, "registered six/eighteen/mesh denominator differs")
    cases = matrix.get("cases")
    expected = [{"case_id": "nasa6061-" + shape + "-rpm" + rpm, "load_shape": shape, "rpm": rpm, "total_force_N": "50"}
                for shape in SHAPES for rpm in RPMS]
    require(cases == expected, "complete exact ordered six-case matrix required")
    return cases


def load_core(raw):
    name = "_ae03_stiffening_sealed_" + sha(raw)[:16]
    module = types.ModuleType(name)
    module.__file__ = str(HERE / MODEL_FILE)
    sys.modules[name] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def acquire_claim(directory, bindings):
    require(not directory.is_symlink(), "symlink result directory refused")
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "capture-claim.json").open("xb") as stream:
        stream.write(canonical({**bindings, "status": "started", "created_at": datetime.now(timezone.utc).isoformat(),
                                "runtime": {"python": platform.python_version(), "implementation": sys.implementation.name}}) + b"\n")


def error(exc):
    return {"class": type(exc).__name__, "reason": str(exc)}


def scales(card, case):
    L = number(card["geometry"]["span_m"])
    F = number(case["total_force_N"])
    b, h = number(card["geometry"]["chord_m"]), number(card["geometry"]["thickness_m"])
    EI = number(card["material"]["youngs_modulus_Pa"]) * b * h**3 / 12
    return {"force": F, "moment": F*L, "displacement": F*L**3/EI,
            "slope": F*L**2/EI, "curvature": F*L/EI, "energy": F**2*L**3/EI,
            "force_scale": F*L**2/EI}


def residual(value, scale, tolerance):
    value, scale, tolerance = abs(Fraction(value)), abs(Fraction(scale)), number(tolerance)
    return {"absolute_residual": ratio(value), "scale": ratio(scale),
            "normalized_residual": ratio(value/scale) if scale else None,
            "gate": str(tolerance), "passed": value <= tolerance*scale if scale else value == 0}


def primary_gates(result, card, case, protocol):
    s, gates = scales(card, case), protocol["primary_residual_gates"]
    ub, ug, work = (number(result[k]) for k in ("bending_energy_J", "geometric_energy_J", "load_work_J"))
    checks = {"work_energy": residual(work - 2*(ub+ug), max(Fraction(1), abs(work), 2*abs(ub+ug)), protocol["discrete_energy_relative_gate"]),
        "free_dof": residual(number(result["free_dof_residual_dimensionless"]), s["force_scale"], gates["free_dof_residual_over_force_scale"]),
        "force_reaction": residual(number(result["force_reaction_residual_N"]), s["force"], gates["force_reaction_residual_over_F"]),
        "moment_balance": residual(number(result["moment_balance_residual_N_m"]), s["moment"], gates["moment_balance_residual_over_FL"])}
    require(isinstance(result.get("nodes"), list) and len(result["nodes"]) == result["elements"]+1
            and isinstance(result.get("element_fields"), list) and len(result["element_fields"]) == result["elements"],
            "complete nodal/element result denominator required")
    exact = {"root_deflection_zero": number(result["nodes"][0]["deflection_m"]) == 0,
             "root_slope_zero": number(result["nodes"][0]["slope_rad"]) == 0,
             "free_tip_axial_force_zero": number(result["element_fields"][-1]["axial_force_endpoints_N"][-1]) == 0}
    if s["force"] == 0:
        exact["zero_force_response"] = all(number(result[k]) == 0 for k in (
            "tip_deflection_m", "tip_slope_rad", "root_reaction_force_N", "root_reaction_moment_N_m",
            "bending_energy_J", "geometric_energy_J", "load_work_J"))
    return {"passed": all(r["passed"] for r in checks.values()) and all(exact.values()),
            "relative_checks": checks, "exact_checks": exact,
            "interpretation": "Discrete numerical equilibrium only; no continuum-error or physical-uncertainty bound."}


def monotonic(first, second, increasing, tolerance):
    a, b = number(first), number(second)
    violation = max(Fraction(0), a-b if increasing else b-a)
    answer = residual(violation, max(Fraction(1), abs(a), abs(b)), tolerance)
    answer.update(direction="nondecreasing" if increasing else "nonincreasing",
                  first=first, second=second, scale_definition="max(1J,abs(first load work),abs(second load work))")
    return answer


def parent_parity(result, parent, tolerance):
    tip = parent["result"]["interfaces"][-1]
    expected = {"tip_deflection_m": tip["deflection_m"], "tip_slope_rad": tip["slope_rad"],
                "root_reaction_force_N": parent["result"]["root_transverse_force_N"],
                "root_reaction_moment_N_m": parent["result"]["root_bending_moment_N_m"]}
    checks = {}
    for key, value in expected.items():
        actual, reference = number(result[key]), Fraction(str(value))
        if key.startswith("root_reaction"):
            actual, reference = abs(actual), abs(reference)
        checks[key] = residual(actual-reference, abs(reference), tolerance)
    return {"status": "passed" if all(r["passed"] for r in checks.values()) else "failed",
        "fields": checks, "parent_case": parent["case"], "parent_input_rpm_preserved": parent["input"]["rpm"],
        "interpretation": "New zero-speed fields versus frozen unprestressed parent compliance/reaction magnitudes; parent1500rpm input and nominal stress are not rewritten. Exact50N normalization has the declared numerical parent-load difference."}


def refinement(a, b, s):
    names = {"tip_deflection_m": "displacement", "tip_slope_rad": "slope",
             "root_reaction_moment_N_m": "moment", "load_work_J": "energy"}
    return {key: {"signed_difference": ratio(number(b[key])-number(a[key])),
                  "scaled_absolute_difference": ratio(abs(number(b[key])-number(a[key]))/abs(s[scale])) if s[scale] else None}
            for key, scale in names.items()}


def build_study(core, card, cases, parents, protocol, files, freeze_sha256, input_hashes, contract):
    results = []
    for case in cases:
        for elements in MESHES:
            row = {"case_id": case["case_id"], "elements": elements, "result": None}
            try:
                result = core.solve(deepcopy(card), deepcopy(case), elements)
                row["result"] = result
                require(isinstance(result, dict) and result.get("case_id") == case["case_id"] and result.get("elements") == elements
                        and result.get("source_sha256") == files[MODEL_FILE]
                        and result.get("input_sha256") == {"card": sha(canonical(card)), "case": sha(canonical(case)), "elements": sha(canonical(elements))},
                        "primary result/input/source identity differs")
                require(result.get("status") in {"within_authored_1D_domain", "outside_authored_1D_domain"}, "unknown primary domain status")
                for key in ("tip_deflection_m", "tip_slope_rad", "root_reaction_force_N", "root_reaction_moment_N_m",
                            "maximum_abs_FE_normal_stress_Pa", "load_work_J"):
                    number(result[key])
                row.update(status="computed", numerical_gates=primary_gates(result, card, case, protocol))
            except Exception as exc:
                row.update(status="error", error=error(exc))
            results.append(row)
    require(len(results) == 18, "all eighteen primary attempts required")
    lookup = {(r["case_id"], r["elements"]): r for r in results}
    comparisons = []
    for case in cases:
        rows = [lookup[(case["case_id"], n)] for n in MESHES]
        comparison = {"case_id": case["case_id"], "load_shape": case["load_shape"], "rpm": case["rpm"],
            "status": "unavailable", "numerical_support": False, "mesh_refinement_differences": None, "nested_work_gates": None,
            "zero_speed_parent_parity": None, "speed_work_gates": None, "rotation_vs_zero_rpm64": None}
        if all(r["status"] == "computed" for r in rows):
            data = [r["result"] for r in rows]
            s = scales(card, case)
            comparison.update(status="available", mesh_refinement_differences={
                str(a)+"_to_"+str(b): refinement(data[i], data[i+1], s) for i, (a,b) in enumerate(zip(MESHES, MESHES[1:]))},
                mesh_difference_interpretation="Descriptors only, never a rigorous error bound.",
                nested_work_gates=[monotonic(data[i]["load_work_J"], data[i+1]["load_work_J"], True,
                    protocol["primary_residual_gates"]["nested_compliance_relative_roundoff"]) for i in range(2)])
            if case["rpm"] == "0":
                parent = parents["nasa_uniform" if case["load_shape"] == "uniform" else "nasa_triangular"]
                comparison["zero_speed_parent_parity"] = [{"elements": n, **parent_parity(r, parent,
                    protocol["parent_zero_speed_relative_gate"])} for n, r in zip(MESHES, data)]
            zero_id = "nasa6061-"+case["load_shape"]+"-rpm0"
            previous_rpm = RPMS[max(0, RPMS.index(case["rpm"])-1)]
            previous_id = "nasa6061-"+case["load_shape"]+"-rpm"+previous_rpm
            referenced = {case["case_id"], previous_id, zero_id}
            supported = all(lookup[(identity,n)]["status"] == "computed"
                and lookup[(identity,n)].get("numerical_gates",{}).get("passed",False)
                for identity in referenced for n in MESHES)
            comparison.update(numerical_support=supported,
                              status="available" if supported else "available_descriptive_only")
            if all(lookup[(previous_id,n)]["status"] == "computed" for n in MESHES):
                comparison["speed_work_gates"] = [monotonic(lookup[(previous_id,n)]["result"]["load_work_J"],
                    r["load_work_J"], False, protocol["primary_residual_gates"]["speed_compliance_relative_roundoff"])
                    for n,r in zip(MESHES,data)]
            if lookup[(zero_id,64)]["status"] == "computed":
                zero = lookup[(zero_id,64)]["result"]
                comparison["rotation_vs_zero_rpm64"] = {key: {"signed_difference": ratio(number(data[-1][key])-number(zero[key])),
                    "ratio_to_zero_rpm": ratio(number(data[-1][key])/number(zero[key])) if number(zero[key]) else None}
                    for key in ("tip_deflection_m", "tip_slope_rad", "load_work_J", "maximum_abs_FE_normal_stress_Pa")}
            previous_comparisons = {c["case_id"]: c for c in comparisons}
            supported = comparison["numerical_support"] and comparison["speed_work_gates"] is not None
            supported = supported and all(g["passed"] for g in comparison["nested_work_gates"] + (comparison["speed_work_gates"] or []))
            supported = supported and all(previous_comparisons[r]["numerical_support"] for r in referenced
                                          if r != case["case_id"] and r in previous_comparisons)
            if comparison["zero_speed_parent_parity"] is not None:
                supported = supported and all(p["status"] == "passed" for p in comparison["zero_speed_parent_parity"])
            comparison.update(numerical_support=supported, status="available" if supported else "available_descriptive_only")
        comparisons.append(comparison)
    require(len(comparisons) == 6, "all six case comparisons required")
    failures = [r["case_id"]+":"+str(r["elements"]) for r in results if r["status"] == "error"
                or not r.get("numerical_gates", {}).get("passed", False)]
    for c in comparisons:
        if c["status"] != "available" or c["speed_work_gates"] is None:
            failures.append(c["case_id"]+":comparison_unavailable")
        else:
            if not all(g["passed"] for g in c["nested_work_gates"]+c["speed_work_gates"]):
                failures.append(c["case_id"]+":variational_gate")
            if c["zero_speed_parent_parity"] is not None and not all(g["status"] == "passed" for g in c["zero_speed_parent_parity"]):
                failures.append(c["case_id"]+":parent_parity")
    outside = sum(r["status"] == "computed" and r["result"]["status"] == "outside_authored_1D_domain" for r in results)
    return {"schema": SCHEMA, "study_id": STUDY_ID,
        "status": "retained_errors_or_primary_gate_failures" if failures else "complete_primary_assessment",
        "source_freeze_sha256": freeze_sha256, "source_files_sha256": files, "input_raw_sha256": input_hashes,
        "parent_files_sha256": contract["parent_files_sha256"], "scheduled_cases": 6,
        "scheduled_primary_solves": 18, "attempted_primary_solves": len(results), "primary_results": results,
        "case_comparisons": comparisons, "primary_gate_failures": failures, "outside_domain_mesh_outcomes": outside,
        "independent_continuum_assessment": "separate_pending", "new_measurements": 0,
        "physical_feasibility": "not_established", "flight_authority": "none", "qualified_allowable_Pa": None,
        "fatigue_damage": None, "life": None, "evidence_class": "authored_mechanism_sensitivity",
        "limits": ["All load/spin alternatives concern the same hypothetical beam; no new specimens or source uncertainty are inferred.",
                   "Primary FE balances and mesh descriptors do not prove continuum accuracy, material strength, rotor readiness or fatigue life."]}


def prepare_payload(value, maximum=ABSOLUTE_BYTES):
    raw = canonical(value) + b"\n"
    if len(raw) <= maximum:
        return raw, None
    diagnostic = {"schema": "ae03-stiffening-capture-failure/1.0.0", "study_id": STUDY_ID,
        "status": "absolute_serialization_limit_exceeded", "source_freeze_sha256": value["source_freeze_sha256"],
        "input_raw_sha256": value["input_raw_sha256"], "computed_primary_rows": len(value["primary_results"]),
        "serialized_bytes": len(raw), "absolute_limit_bytes": maximum,
        "all_primary_results_retained": False, "scientific_success": False}
    return None, diagnostic


def self_test():
    """Authored pipeline/retention checks, not mechanics or registered cases."""
    card = {"geometry": {"span_m": "1", "chord_m": "1", "thickness_m": "1"},
            "material": {"youngs_modulus_Pa": "12"}}
    cases = [{"case_id": "nasa6061-"+shape+"-rpm"+rpm, "load_shape": shape, "rpm": rpm, "total_force_N": "50"}
             for shape in SHAPES for rpm in RPMS]
    parents = {name: {"case": name, "input": {"rpm": 1500}, "result": {
        "interfaces": [{"deflection_m": 0, "slope_rad": 0}, {"deflection_m": 1, "slope_rad": 2}],
        "root_transverse_force_N": 50, "root_bending_moment_N_m": 3}} for name in ("nasa_uniform", "nasa_triangular")}
    protocol = {"schema": "ae03-centrifugal-stiffening-protocol/1.0.0", "study_id": STUDY_ID,
        "discrete_energy_relative_gate": "1e-35", "parent_zero_speed_relative_gate": "1e-10",
        "primary_residual_gates": {key: "1e-35" for key in ("free_dof_residual_over_force_scale", "force_reaction_residual_over_F",
            "moment_balance_residual_over_FL", "nested_compliance_relative_roundoff", "speed_compliance_relative_roundoff")}}
    files, contract = {MODEL_FILE: "0"*64}, {"parent_files_sha256": {}}

    class Mock:
        mode = "normal"
        calls = 0

        def solve(self, card, case, elements):
            self.calls += 1
            special = case == cases[0] and elements == 16
            if special and self.mode == "error":
                raise ValueError("authored retained failure")
            work = "2" if self.mode == "speed" and case["rpm"] == "1500" or self.mode == "nested" and special else "1"
            tip = "1.1" if self.mode == "parent" and case["rpm"] == "0" else "1"
            result = {"case_id": case["case_id"], "elements": elements,
                "source_sha256": files[MODEL_FILE], "input_sha256": {"card": sha(canonical(card)),
                    "case": sha(canonical(case)), "elements": sha(canonical(elements))},
                "status": "outside_authored_1D_domain" if special and self.mode == "outside" else "within_authored_1D_domain",
                "tip_deflection_m": tip, "tip_slope_rad": "2", "root_reaction_force_N": "-50", "root_reaction_moment_N_m": "-3",
                "bending_energy_J": "1" if work == "2" else ".5", "geometric_energy_J": "0", "load_work_J": work,
                "free_dof_residual_dimensionless": "0", "force_reaction_residual_N": "0", "moment_balance_residual_N_m": "0",
                "maximum_abs_FE_normal_stress_Pa": "4",
                "nodes": [{"index": i, "deflection_m": "0" if i == 0 else tip, "slope_rad": "0" if i == 0 else "2"} for i in range(elements+1)],
                "element_fields": [{"axial_force_endpoints_N": ["0", "0"]} for _ in range(elements)]}
            if special and self.mode == "energy":
                result["bending_energy_J"] = "2"
            if special and self.mode == "source":
                result["source_sha256"] = "f"*64
            if special and self.mode == "summary_error":
                result["tip_deflection_m"] = "NaN"
            return result

    core = Mock()
    def build():
        return build_study(core, card, cases, parents, protocol, files, "f"*64, {}, contract)
    normal = build()
    assert normal["status"] == "complete_primary_assessment" and core.calls == 18
    assert len(normal["primary_results"]) == 18 and len(normal["case_comparisons"]) == 6
    checks = 1
    for mode in ("error", "energy", "source", "nested", "speed", "parent", "summary_error"):
        core.mode = mode
        outcome = build()
        assert outcome["status"] == "retained_errors_or_primary_gate_failures"
        assert len(outcome["primary_results"]) == 18 and len(outcome["case_comparisons"]) == 6
        if mode == "energy":
            assert not outcome["case_comparisons"][0]["numerical_support"]
            assert outcome["case_comparisons"][0]["status"] == "available_descriptive_only"
        checks += 1
    core.mode = "outside"
    outside = build()
    assert outside["status"] == "complete_primary_assessment" and outside["outside_domain_mesh_outcomes"] == 1
    assert outside["case_comparisons"][0]["numerical_support"]
    checks += 1
    raw, diagnostic = prepare_payload(normal)
    assert diagnostic is None and strict_json(raw) == normal and raw == prepare_payload(normal)[0]
    limited, diagnostic = prepare_payload(normal, maximum=32)
    assert limited is None and diagnostic["all_primary_results_retained"] is False and not diagnostic["scientific_success"]
    checks += 1
    assert residual(Fraction(1,10**40), Fraction(1), "1e-35")["passed"]
    assert not residual(Fraction(1,10**34), Fraction(1), "1e-35")["passed"]
    assert residual(0,0,"1e-35")["passed"] and not residual(1,0,"1e-35")["passed"]
    checks += 1
    matrix = {"schema": "ae03-centrifugal-stiffening-matrix/1.0.0", "study_id": STUDY_ID,
        "elements": list(MESHES), "scheduled_cases": 6, "scheduled_primary_solves": 18,
        "card_sha256": sha(canonical(card)), "source_contract_sha256": sha(canonical(contract)), "cases": cases}
    protocol.update(card_sha256=matrix["card_sha256"], source_contract_sha256=matrix["source_contract_sha256"])
    matrix_shape(canonical(card), canonical(contract), matrix, protocol)
    bad = deepcopy(matrix)
    bad["cases"][1] = deepcopy(bad["cases"][0])
    try:
        matrix_shape(canonical(card), canonical(contract), bad, protocol)
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate/missing case accepted")
    checks += 1
    with tempfile.TemporaryDirectory(prefix="ae03-stiffening-claim-authored-") as folder:
        directory = Path(folder).resolve()
        def contender(_):
            try:
                acquire_claim(directory, {"fixture": "authored"})
                return "claimed"
            except FileExistsError:
                return "refused"
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(contender, range(2))) == ["claimed", "refused"]
        first = (directory/"capture-claim.json").read_bytes()
        assert contender(2) == "refused" and (directory/"capture-claim.json").read_bytes() == first
    checks += 1
    with tempfile.TemporaryDirectory(prefix="ae03-stiffening-failure-authored-") as folder:
        base = Path(folder).resolve()
        (base/"results").mkdir()
        failure = base/"results/capture-failure.json"
        failure.write_bytes(canonical({"status": "failed_after_claim"}))
        imports = []
        def forbidden(_):
            imports.append(True)
            raise AssertionError("unknown failed capture restarted mechanics")
        with patch.dict(globals(), {"HERE": base, "RESULT_PATH": base/"results/study.json", "FAILURE_PATH": failure,
                "CLAIM_PATH": base/"results/capture-claim.json", "verify_freeze": lambda _: ({},{}), "load_core": forbidden}):
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = main(["--check", "--freeze-sha256", "f"*64, "--source-root", str(base)])
            assert code == 1 and not imports and "full first payload" in stderr.getvalue()
    checks += 1
    return {"status": "PASS", "authored_checks": checks, "model_calls": 0, "registered_cases_solved": 0,
            "scope": "Mock eighteen-result/six-comparison gates, retention, exact ratios and capture ownership only"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--self-test", action="store_true")
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--source-root", type=Path)
    args = parser.parse_args(argv)
    claimed = False
    try:
        if args.self_test:
            require(args.freeze_sha256 is None and args.source_root is None, "self-test uses no registered inputs")
            print(json.dumps(self_test(),sort_keys=True))
            return 0
        require(args.source_root is not None, "explicit --source-root required")
        files, verified = verify_freeze(args.freeze_sha256)
        if args.capture:
            require(not CLAIM_PATH.exists() and not RESULT_PATH.exists() and not FAILURE_PATH.exists(), "immutable claim/result/failure already exists")
        else:
            require(RESULT_PATH.is_file() and not FAILURE_PATH.exists(), "no full first payload; diagnostic/unknown failure cannot restart execution")
        card, matrix, protocol, contract = (strict_json(verified[n]) for n in ("card.json", "matrix.json", "protocol.json", "source-contract.json"))
        parents = source_inputs(args.source_root, contract, verified["card.json"])
        cases = matrix_shape(verified["card.json"], verified["source-contract.json"], matrix, protocol)
        inputs = {n: sha(verified[n]) for n in ("card.json", "matrix.json", "protocol.json", "source-contract.json")}
        bindings = {"study_id": STUDY_ID, "source_freeze_sha256": args.freeze_sha256,
                    "source_files_sha256": files, "input_raw_sha256": inputs, "parent_files_sha256": contract["parent_files_sha256"]}
        if args.capture:
            acquire_claim(HERE/"results", bindings)
            claimed = True
        else:
            claim = strict_json(confined_file(HERE,"results/capture-claim.json"))
            require(claim.get("status") == "started" and all(claim.get(k) == v for k,v in bindings.items()), "first claim/source bindings differ")
        value = build_study(load_core(verified[MODEL_FILE]), card, cases, parents, protocol, files,
                            args.freeze_sha256, inputs, contract)
        raw, diagnostic = prepare_payload(value)
        if diagnostic is not None:
            if args.capture:
                with FAILURE_PATH.open("xb") as stream:
                    stream.write(canonical(diagnostic)+b"\n")
            print(json.dumps(diagnostic,sort_keys=True))
            return 1
        if args.capture:
            with RESULT_PATH.open("xb") as stream:
                stream.write(raw)
            matched = None
        else:
            first = confined_file(HERE,"results/study.json",ABSOLUTE_BYTES)
            require(first == raw, "first study replay bytes differ")
            matched = True
        met = len(raw) <= TARGET_BYTES
        print(json.dumps({"status": value["status"] if met else "JSON_target_exceeded_first_output_retained",
            "mode": "capture" if args.capture else "check", "bytes": len(raw), "sha256": sha(raw),
            "target_bytes_met": met, "exact_replay_bytes_match": matched, "primary_gate_failures": value["primary_gate_failures"],
            "outside_domain_mesh_outcomes": value["outside_domain_mesh_outcomes"]},sort_keys=True))
        return 0 if met and value["status"] == "complete_primary_assessment" else 1
    except Exception as exc:
        detail = {"status": "driver_error", "error": error(exc)}
        if claimed:
            try:
                diagnostic = {"schema": "ae03-stiffening-capture-failure/1.0.0", "study_id": STUDY_ID,
                    "status": "failed_after_claim", "source_freeze_sha256": args.freeze_sha256,
                    "all_primary_results_retained": False, "scientific_success": False,
                    "error": {"class": type(exc).__name__, "reason": str(exc)[:2000]}, "reason_truncated": len(str(exc)) > 2000}
                with FAILURE_PATH.open("xb") as stream:
                    stream.write(canonical(diagnostic)+b"\n")
                detail["failure_diagnostic_retained"] = True
            except Exception as failure:
                detail["failure_diagnostic_error"] = type(failure).__name__
        print(json.dumps(detail,sort_keys=True),file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
