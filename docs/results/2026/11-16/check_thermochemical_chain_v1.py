"""Post-capture independent arithmetic verification, not an experiment/registration.

This script was written after the thermochemical-chain-v1 source, inputs and
first results were frozen. It pins the exact files independently reviewed and
recomputes 3,840 serialized numerical fields using Fraction and the declared
protocol/species data. It never imports thermochemical_chain, its evaluate()
function, the study runner or the producer package. It writes no files.

The consumer root defaults to four parents above this file (the repository root)
and can be overridden by --consumer-root. Producer results default to the sibling
storage-density/successors/standard-thermodynamics-v1/results directory. Supply
--producer-results to check the same four immutable producer files elsewhere.
The producer originals are required for the independent byte-equality check;
there is no implicit skip or fallback when they are unavailable.

Run from any working directory, without -O:
  PYTHONDONTWRITEBYTECODE=1 python3.12 /absolute/path/to/this_script.py

The 1e-68 normalized arithmetic tolerance accommodates 70-digit serialization.
It is not a physical/model uncertainty, population interval or metrology bound.
The two stored second-law denial records are checked against their independent
Gibbs inequalities; this script does not invoke the consumer to issue refusals.
"""

import argparse
from fractions import Fraction as F
import hashlib
import itertools
import json
from pathlib import Path


EXPECTED_FREEZE_RAW_SHA256 = "f5239a7165dde22943cf2d581c2f0a2e74661c2808d15bc153b77c57588397f9"
EXPECTED_RESULTS_RAW_SHA256 = "898c2b9dd44b4b46bd98f093e15f720e623e010d324dc3c0fe430a716498afed"
EXPECTED_ARTIFACT_RAW_SHA256 = "f712b2ab0406380543e6e9b2089db793711fa2728f92c638f1de0d194159cb9d"
EXPECTED_BINDING_RAW_SHA256 = "c35bd4bc34667d00cd4200011bc520e89852244e1a08294e5d81c0294161dce5"
ARITHMETIC_TOLERANCE = F(1, 10 ** 68)
TEMPERATURE_K = F("298.15")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key in verification input")
            result[key] = value
        return result

    def nonfinite(value):
        raise ValueError("nonfinite JSON constant in verification input")

    return json.loads(path.read_text(), object_pairs_hook=unique, parse_constant=nonfinite)


def verify(root, producer_results):
    if not __debug__:
        raise RuntimeError("verification assertions require execution without -O")
    base = root / "successors/thermochemical-chain-v1"
    assert sha(base / "freeze.json") == EXPECTED_FREEZE_RAW_SHA256, "reviewed freeze bytes changed"
    assert sha(base / "results/study.json") == EXPECTED_RESULTS_RAW_SHA256, "reviewed result bytes changed"
    assert sha(base / "artifact.json") == EXPECTED_ARTIFACT_RAW_SHA256, "reviewed artifact bytes changed"
    assert sha(base / "inputs/producer-bindings.json") == EXPECTED_BINDING_RAW_SHA256, "producer binding bytes changed"
    frozen = read(base / "freeze.json")
    protocol = read(base / "protocol.json")
    stored = read(base / "results/study.json")
    artifact = read(base / "artifact.json")
    for name, expected in frozen["files"].items():
        assert sha(root / name) == expected, ("frozen file changed", name)
    provenance = read(base / "inputs/producer-provenance.json")
    binding = read(base / "inputs/producer-bindings.json")
    for name, pin in provenance["payloads"].items():
        local = base / "inputs/en02-standard-thermodynamics-v1" / name
        original = producer_results / name
        assert local.read_bytes() == original.read_bytes(), ("producer copy mismatch", name)
        assert sha(local) == pin["raw_sha256"] and local.stat().st_size == pin["bytes"], name
    assert len(provenance["payloads"]) == 4
    assert sha(base / "results/study.json") == artifact["payload_sha256"]
    assert artifact["provenance"]["producer_revision"] == "sha256:" + sha(base / "thermochemical_chain.py")
    assert artifact["evidence_class"] == "derived" and artifact["project_id"] == "AE-03"

    payloads = {key: read(base / "inputs/en02-standard-thermodynamics-v1" / (key + ".json"))
                for key in binding["producer_payload_canonical_sha256"]}
    assert len(payloads) == 4
    for key, payload in payloads.items():
        assert hashlib.sha256(canonical(payload)).hexdigest() == binding["producer_payload_canonical_sha256"][key]
    expected_ids = {"/".join(values) for values in itertools.product(
        protocol["axes"]["profiles"], protocol["axes"]["water_phase"], protocol["axes"]["oxygen_supply"],
        protocol["axes"]["product_retained_fraction"], protocol["axes"]["efficiency_basis"])}
    rows = stored["rows"]
    ids = [row["case_id"] for row in rows]
    assert len(ids) == len(set(ids)) == 72 and set(ids) == expected_ids
    assert stored["scheduled_cases"] == stored["completed_cases"] == 72 and stored["failed_cases"] == 0

    numeric_fields = 0
    maximum_error = F(0)

    def equal(actual, expected, where):
        nonlocal numeric_fields, maximum_error
        error = abs(F(actual) - expected) / max(F(1), abs(expected))
        maximum_error = max(maximum_error, error)
        assert error < ARITHMETIC_TOLERANCE, (where, actual, str(expected), str(error))
        numeric_fields += 1

    cross_basis = {}
    energy_by = {}
    mass_by = {}
    for row in rows:
        assert row["status"] == "completed"
        profile, phase, oxygen, retention, basis = row["case_id"].split("/")
        result = row["result"]
        profile_data = protocol["profiles"][profile]
        drive, keep = F(profile_data["drive_efficiency"]), F(retention)
        payload = payloads[phase + "-oxygen-" + oxygen]
        h, s = F(0), F(0)
        masses = {}
        for species in payload["species_ledger"]:
            n = F(species["moles"])
            sign = -1 if species["role"] == "reactant" else 1
            h += sign * n * F(species["standard_formation_enthalpy_J_mol"])
            s += sign * n * F(species["standard_entropy_J_mol_K"])
            masses[species["species_id"]] = n * F(species["molar_mass_g_mol"]) / 1000
        g = h - TEMPERATURE_K * s
        mh, mo = masses["H2_g"], masses["O2_g"]
        mw = masses["H2O_l" if phase == "liquid" else "H2O_g"]
        assert mh + mo == mw

        shaft = sum(F(q["duration_s"]) * sum(map(F, q["shaft_power_W"])) / 2 for q in profile_data["segments"])
        aux = sum(F(q["duration_s"]) * sum(map(F, q["auxiliary_power_W"])) / 2 for q in profile_data["segments"])
        dc = shaft / drive + aux
        # Both registered efficiency representations yield exactly 120913 J/mol.
        extent = dc / 120913
        energies = {"shaft_J": shaft, "dc_J": dc, "auxiliary_J": aux,
                    "reaction_enthalpy_release_J": -h * extent, "maximum_electrical_work_J": -g * extent,
                    "cell_rejected_heat_J": -h * extent - dc, "drive_rejected_heat_J": shaft / drive - shaft,
                    "total_rejected_heat_J": -h * extent - shaft, "exergy_destroyed_J": -g * extent - shaft,
                    "entropy_generated_J_K": (-h * extent - shaft) / TEMPERATURE_K + extent * s,
                    "energy_residual_J": F(0), "entropy_exergy_residual_J": F(0)}
        for key, expected in energies.items():
            equal(result["energy"][key], expected, (row["case_id"], "energy", key))
        assert energies["exergy_destroyed_J"] == TEMPERATURE_K * energies["entropy_generated_J_K"] >= 0

        initial = extent * (mh + (mo if oxygen == "onboard" else 0))
        final = extent * mw * keep
        mass = {"reacted_hydrogen_kg": extent * mh, "consumed_oxygen_kg": extent * mo,
                "produced_water_kg": extent * mw, "all_consumed_reactants_kg": extent * (mh + mo),
                "initial_onboard_reactive_inventory_kg": initial, "final_onboard_reactive_inventory_kg": final,
                "peak_onboard_reactive_inventory_kg": max(initial, final), "final_mass_residual_kg": F(0)}
        for key, expected in mass.items():
            equal(result["mass"][key], expected, (row["case_id"], "mass", key))
        assert len(result["mass_trajectory"]) == len(result["electrical_segments"]) == len(profile_data["segments"])
        cumulative_dc, cumulative_shaft = F(0), F(0)
        for segment, electrical, trajectory in zip(profile_data["segments"], result["electrical_segments"], result["mass_trajectory"]):
            assert segment["segment_id"] == electrical["segment_id"] == trajectory["segment_id"]
            w = F(segment["duration_s"]) * sum(map(F, segment["shaft_power_W"])) / 2
            a = F(segment["duration_s"]) * sum(map(F, segment["auxiliary_power_W"])) / 2
            d = w / drive + a
            cumulative_dc += d
            cumulative_shaft += w
            n = cumulative_dc / 120913
            for key, expected in {"shaft_J": w, "auxiliary_J": a, "dc_J": d,
                                  "cumulative_dc_J": cumulative_dc, "cumulative_shaft_J": cumulative_shaft}.items():
                equal(electrical[key], expected, (row["case_id"], "electrical", key))
            external = F(0) if oxygen == "onboard" else n * mo
            remaining_h = (extent - n) * mh
            remaining_o = (extent - n) * mo if oxygen == "onboard" else F(0)
            retained = n * mw * keep
            expelled = n * mw * (1 - keep)
            current = remaining_h + remaining_o + retained
            assert initial + external - current - expelled == 0
            trajectory_expected = {"extent_mol_water": n, "remaining_hydrogen_kg": remaining_h,
                                   "remaining_onboard_oxygen_kg": remaining_o, "external_oxygen_uptake_kg": external,
                                   "retained_water_kg": retained, "expelled_water_kg": expelled,
                                   "onboard_reactive_inventory_kg": current, "mass_residual_kg": F(0)}
            for key, expected in trajectory_expected.items():
                equal(trajectory[key], expected, (row["case_id"], "trajectory", key))

        expected_case = {"schema_version": "ae03/thermochemical-chain/1.0.0", "case_id": row["case_id"],
                         "conditions": protocol["conditions"], "water_product_phase": phase, "oxygen_supply": oxygen,
                         "product_retained_fraction": retention,
                         "efficiency": {"basis": basis, "value": "0.5" if basis == "LHV" else
                                        {"numerator": "120913", "denominator": "285830"}},
                         "drive_efficiency": profile_data["drive_efficiency"], "segments": profile_data["segments"],
                         "producer_payload_sha256": binding["producer_payload_canonical_sha256"]}
        assert hashlib.sha256(canonical(expected_case)).hexdigest() == result["case_sha256"]
        assert result["conditions"] == protocol["conditions"] and result["water_product_phase"] == phase
        assert result["oxygen_supply"] == oxygen and result["declared_efficiency_basis"] == basis
        assert result["producer_payload_sha256"] == binding["producer_payload_canonical_sha256"]
        assert result["producer_binding_file_sha256"] == EXPECTED_BINDING_RAW_SHA256
        assert result["consumer_code_sha256"] == sha(base / "thermochemical_chain.py")
        assert result["source_transcription_sha256"] == binding["source_transcription_sha256"]
        efficiency_limits = {"maximum_for_declared_basis": -g / (241826 if basis == "LHV" else 285830),
                             "effective_HHV_efficiency": F(120913, 285830), "effective_LHV_efficiency": F(1, 2)}
        assert set(result["efficiency_limits"]) == set(efficiency_limits)
        for key, expected in efficiency_limits.items():
            equal(result["efficiency_limits"][key], expected, (row["case_id"], "efficiency", key))

        pairing = (profile, phase, oxygen, retention)
        if pairing in cross_basis:
            for key in ("energy", "mass", "electrical_segments", "mass_trajectory"):
                assert result[key] == cross_basis[pairing][key]
        else:
            cross_basis[pairing] = result
        energy_by[(profile, oxygen, retention, basis, phase)] = (energies, extent)
        mass_by[(profile, phase, retention, basis, oxygen)] = mass

    assert numeric_fields == 3840
    comparison_keys = [(item["comparison"], item["pair"]) for item in stored["comparisons"]]
    assert len(comparison_keys) == len(set(comparison_keys)) == 108
    assert all(item["passed"] is True for item in stored["comparisons"]) and not stored["comparison_failures"]
    counts = {name: sum(key[0] == name for key in comparison_keys) for name in set(key[0] for key in comparison_keys)}
    assert counts == {"equivalent_heating_value_basis": 36, "water_phase_heat_difference": 36, "oxidizer_supply_mass_boundary": 36}
    assert len(cross_basis) == 36
    for key, (energies, extent) in energy_by.items():
        profile, oxygen, retention, basis, phase = key
        if phase == "liquid":
            assert energies["total_rejected_heat_J"] - energy_by[(profile, oxygen, retention, basis, "ideal_gas")][0]["total_rejected_heat_J"] == 44004 * extent
    for key, mass in mass_by.items():
        profile, phase, retention, basis, oxygen = key
        if oxygen == "onboard":
            external = mass_by[(profile, phase, retention, basis, "external")]
            assert mass["initial_onboard_reactive_inventory_kg"] - external["initial_onboard_reactive_inventory_kg"] == mass["consumed_oxygen_kg"]
    assert len(stored["second_law_denials"]) == 2
    assert {item["phase"] for item in stored["second_law_denials"]} == {"liquid", "ideal_gas"}
    for denial in stored["second_law_denials"]:
        assert denial["status"] == "expected_refusal" and "Gibbs-work" in denial["reason"]
        # At LHV efficiency1, 241826 J/mol DC exceeds either phase's Gibbs work.
        phase_payload = payloads[denial["phase"] + "-oxygen-onboard"]
        h = s = F(0)
        for species in phase_payload["species_ledger"]:
            signed_moles = F(species["moles"]) * (-1 if species["role"] == "reactant" else 1)
            h += signed_moles * F(species["standard_formation_enthalpy_J_mol"])
            s += signed_moles * F(species["standard_entropy_J_mol_K"])
        assert F(241826) > -(h - TEMPERATURE_K * s)

    return {"status": "PASS", "evidence_stage": "post-capture independent arithmetic verification",
            "new_experiment": False, "preregistration": False, "imports_consumer_evaluate": False,
            "frozen_files_sha_verified": len(frozen["files"]), "producer_raw_byte_equalities": 4,
            "unique_registered_cases_independently_recomputed": 72, "numeric_output_fields_checked": numeric_fields,
            "maximum_normalized_roundtrip_error": format(float(maximum_error), ".17e"),
            "maximum_normalized_roundtrip_error_exact": str(maximum_error), "arithmetic_support_tolerance": "1e-68",
            "comparisons": counts, "second_law_denial_records_checked": 2,
            "results_raw_sha256": sha(base / "results/study.json"), "artifact_raw_sha256": sha(base / "artifact.json"),
            "freeze_raw_sha256": sha(base / "freeze.json"), "writes": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--consumer-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--producer-results", type=Path)
    args = parser.parse_args()
    root = args.consumer_root.resolve(strict=True)
    producer = (args.producer_results or root.parent / "storage-density/successors/standard-thermodynamics-v1/results").resolve(strict=True)
    print(json.dumps(verify(root, producer), sort_keys=True))


if __name__ == "__main__":
    main()
