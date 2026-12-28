"""Frozen finite thermochemical reference calculations using EN-02 artifacts."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from thermochemical_chain import IMPLEMENTATION_SHA256, KEYS, VERSION, digest, evaluate, read


def artifacts():
    provenance = read(HERE / "inputs/producer-provenance.json")
    result = {}
    for key in sorted(KEYS):
        name = key + ".json"
        path = HERE / "inputs/en02-standard-thermodynamics-v1" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != provenance["payloads"][name]["raw_sha256"]:
            raise ValueError("Selected producer artifact bytes changed")
        result[key] = read(path)
    return result


def cases(protocol, payloads):
    hashes = {k: digest(v) for k, v in payloads.items()}
    result = []
    for profile in protocol["axes"]["profiles"]:
        for phase in protocol["axes"]["water_phase"]:
            for oxygen in protocol["axes"]["oxygen_supply"]:
                for retention in protocol["axes"]["product_retained_fraction"]:
                    for basis in protocol["axes"]["efficiency_basis"]:
                        result.append({"schema_version": VERSION, "case_id": "/".join((profile, phase, oxygen, retention, basis)),
                                       "conditions": deepcopy(protocol["conditions"]), "water_product_phase": phase,
                                       "oxygen_supply": oxygen, "product_retained_fraction": retention,
                                       "efficiency": {"basis": basis, "value": "0.5" if basis == "LHV" else {"numerator": "120913", "denominator": "285830"}},
                                       "drive_efficiency": protocol["profiles"][profile]["drive_efficiency"],
                                       "segments": deepcopy(protocol["profiles"][profile]["segments"]), "producer_payload_sha256": hashes})
    if len(result) != 72 or len({c["case_id"] for c in result}) != 72:
        raise ValueError("Registered matrix changed")
    return result


def diagnostic():
    frozen = read(HERE / "freeze.json")
    for name, expected in frozen["files"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Frozen source/input changed: " + name)
    protocol, payloads = read(HERE / "protocol.json"), artifacts()
    declared = cases(protocol, payloads)
    rows, lookup = [], {}
    for case in declared:
        try:
            result = evaluate(case, payloads)
            lookup[case["case_id"]] = result
            rows.append({"case_id": case["case_id"], "status": "completed", "result": result})
        except Exception as exc:
            rows.append({"case_id": case["case_id"], "status": "failed", "error_type": type(exc).__name__, "error": str(exc)})
    checks, failures = [], []
    if len(lookup) == 72:
        for profile in protocol["axes"]["profiles"]:
            for phase in protocol["axes"]["water_phase"]:
                for oxygen in protocol["axes"]["oxygen_supply"]:
                    for retention in protocol["axes"]["product_retained_fraction"]:
                        prefix = "/".join((profile, phase, oxygen, retention))
                        a, b = lookup[prefix + "/LHV"], lookup[prefix + "/HHV"]
                        ok = all(a[k] == b[k] for k in ("energy", "mass", "electrical_segments", "mass_trajectory"))
                        checks.append({"comparison": "equivalent_heating_value_basis", "pair": prefix, "passed": ok})
                        if not ok: failures.append(prefix)
            for oxygen in protocol["axes"]["oxygen_supply"]:
                for retention in protocol["axes"]["product_retained_fraction"]:
                    for basis in protocol["axes"]["efficiency_basis"]:
                        a = lookup["/".join((profile, "liquid", oxygen, retention, basis))]
                        b = lookup["/".join((profile, "ideal_gas", oxygen, retention, basis))]
                        extent = F(a["energy"]["dc_J"]) / 120913
                        residual = F(a["energy"]["total_rejected_heat_J"]) - F(b["energy"]["total_rejected_heat_J"]) - 44004 * extent
                        ok = abs(residual) < F(1, 10 ** 50) * max(1, abs(44004 * extent)) and a["mass"] == b["mass"]
                        checks.append({"comparison": "water_phase_heat_difference", "pair": "/".join((profile, oxygen, retention, basis)), "passed": ok,
                                       "roundtrip_decimal_residual_J": str(residual)})
                        if not ok: failures.append(profile + "/phase")
            for phase in protocol["axes"]["water_phase"]:
                for retention in protocol["axes"]["product_retained_fraction"]:
                    for basis in protocol["axes"]["efficiency_basis"]:
                        a = lookup["/".join((profile, phase, "onboard", retention, basis))]
                        b = lookup["/".join((profile, phase, "external", retention, basis))]
                        names = ("reacted_hydrogen_kg", "consumed_oxygen_kg", "produced_water_kg", "all_consumed_reactants_kg")
                        residual = F(a["mass"]["initial_onboard_reactive_inventory_kg"]) - F(b["mass"]["initial_onboard_reactive_inventory_kg"]) - F(a["mass"]["consumed_oxygen_kg"])
                        ok = a["energy"] == b["energy"] and all(a["mass"][n] == b["mass"][n] for n in names) and abs(residual) < F(1, 10 ** 50)
                        checks.append({"comparison": "oxidizer_supply_mass_boundary", "pair": "/".join((profile, phase, retention, basis)), "passed": ok,
                                       "roundtrip_decimal_residual_kg": str(residual)})
                        if not ok: failures.append(profile + "/oxidizer")
    denials = []
    for phase in protocol["axes"]["water_phase"]:
        case = deepcopy(declared[0]); case.update(case_id="unsupported-efficiency/" + phase, water_product_phase=phase,
                                                 efficiency={"basis": "LHV", "value": "1"})
        try:
            evaluate(case, payloads)
        except ValueError as exc:
            expected = "Gibbs-work bound" in str(exc)
            denials.append({"phase": phase, "status": "expected_refusal" if expected else "unexpected_refusal", "reason": str(exc)})
            if not expected: failures.append("wrong second-law refusal/" + phase)
        else:
            failures.append("unphysical efficiency accepted/" + phase)
    return {"version": "ae03-thermochemical-reference-study-1.0.0", "protocol_sha256": digest(protocol), "freeze_sha256": digest(frozen),
            "scheduled_cases": 72, "completed_cases": len(lookup), "failed_cases": 72 - len(lookup),
            "comparisons": checks, "comparison_failures": failures, "second_law_denials": denials, "rows": rows,
            "new_measurements": 0, "independent_confirmatory_units": 0,
            "scope": "Fixed standard-state subledger; no actual device, feed, thermal hardware or aircraft feasibility inference"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = diagnostic()
    path = HERE / "results/study.json"
    if args.check:
        if read(path) != result:
            raise ValueError("First scientific reference results changed")
        artifact = read(HERE / "artifact.json")
        if artifact["payload_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("Scientific study artifact bytes changed")
        expected = {"schema_version": "0.1.0", "project_id": "AE-03", "producer_version": "1.0.0",
                    "payload_path": "results/study.json", "payload_schema": "ae03-thermochemical-reference-study-1.0.0",
                    "evidence_class": "derived"}
        if any(artifact.get(k) != v for k, v in expected.items()) or artifact["provenance"]["producer_revision"] != "sha256:" + IMPLEMENTATION_SHA256:
            raise ValueError("Scientific artifact identity/evidence boundary changed")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as stream:
            json.dump(result, stream, sort_keys=True, indent=2); stream.write("\n")
        provenance = read(HERE / "inputs/producer-provenance.json")
        artifact = {"schema_version": "0.1.0", "artifact_id": "ae03-thermochemical-reference-study-v1",
                    "project_id": "AE-03", "artifact_type": "thermochemical-reference-study",
                    "producer_version": "1.0.0", "payload_path": "results/study.json",
                    "payload_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "payload_schema": "ae03-thermochemical-reference-study-1.0.0", "evidence_class": "derived",
                    "units": {"energy": "J", "power": "W", "mass": "kg", "time": "s", "entropy": "J/K", "efficiency": "1"},
                    "provenance": {"source_refs": ["urn:sha256:" + p["raw_sha256"] for p in provenance["payloads"].values()],
                                   "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                                   "producer_revision": "sha256:" + IMPLEMENTATION_SHA256,
                                   "parent_artifact_ids": []},
                    "limitations": ["Derived central-value reference calculation with authored power/efficiency/retention assumptions.",
                                    "No actual device, feed, thermal hardware, installed mass or aircraft feasibility claim.",
                                    "No new measurements, independent confirmatory units or physical uncertainty model."]}
        with (HERE / "artifact.json").open("x") as stream:
            json.dump(artifact, stream, sort_keys=True, indent=2); stream.write("\n")
    print(json.dumps({"status": "PASS" if result["completed_cases"] == 72 and not result["comparison_failures"] else "FAILED",
                      "completed": result["completed_cases"], "comparisons": len(result["comparisons"]),
                      "comparison_failures": len(result["comparison_failures"]), "second_law_refusals": len(result["second_law_denials"])}))
    if result["completed_cases"] != 72 or result["comparison_failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
