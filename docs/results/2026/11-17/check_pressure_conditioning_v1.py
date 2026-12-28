"""Data-only consumer checker using the independent gas/pressure oracles."""

import argparse
import hashlib
import json
from pathlib import Path

import check_gas_pressure_v1 as oracle

ORACLE_SHA256 = "2314cb6ae105176b2a03fb7dd21f40f17d04bda40b688da652177f41df8e9139"


@oracle.private
def check_consumer(value, producer, producer_sha256, card, audit):
    audit.equal("calculation_sha256", value["calculation_sha256"],
                oracle.digest({k:v for k,v in value.items() if k != "calculation_sha256"}))
    audit.equal("schema_version", value["schema_version"], "ae03/pressure-conditioning/1.0.0")
    audit.equal("producer_case_id", value["producer_case_id"], producer["case_id"])
    audit.equal("producer_payload_raw_sha256", value["producer_payload_raw_sha256"], producer_sha256)
    audit.equal("producer_payload_id", value["producer_payload_id"], producer["payload_id"])
    audit.equal("conditions", value["conditions"], producer["conditions"])
    audit.equal("producer_source", value["producer_source"], producer["source"])
    profile = value["work_profile"]
    oracle.require(profile in ("reversible", "lossy"), "registered work profile required")
    eta = "1" if profile == "reversible" else "0.8"
    audit.equal("work_efficiencies", value["authored_isothermal_work_efficiencies"],
                {"compression": eta, "expansion": eta})
    audit.equal("case_id", value["case_id"], producer["case_id"]+"-"+profile)
    conditions = producer["conditions"]
    expected = oracle.conditioning(card, conditions["temperature_K"], conditions["species_pressures_Pa"], eta, eta)
    species = oracle.thermodynamics(card, conditions["temperature_K"], conditions["species_pressures_Pa"])["species"]
    rows = value["verified_species"]
    audit.equal("verified_species_coverage", [row["species_id"] for row in rows], list(oracle.SPECIES))
    for row in rows:
        sid = row["species_id"]
        for key, want in species[sid].items():
            if key.startswith("coefficient_"):
                audit.equal("species."+sid+"."+key, row[key], want)
            else:
                audit.close("species."+sid+"."+key, row[key], want)
    for key, want in expected["reaction"].items():
        audit.close("reaction."+key, value["verified_reaction"][key], want)
    legs = value["conditioning_legs"]
    audit.equal("conditioning_leg_coverage", [leg["species_id"] for leg in legs], list(oracle.SPECIES))
    for actual, want in zip(legs, expected["legs"]):
        sid = want["species_id"]
        mode = "compression" if want["ideal_work_input_J_mol"] > 0 else (
            "expansion" if want["ideal_work_input_J_mol"] < 0 else "unchanged")
        audit.equal(sid+".mode", actual["mode"], mode)
        audit.equal(sid+".efficiency", actual["authored_isothermal_work_efficiency"], eta if mode != "unchanged" else None)
        mapping = {"moles_per_mol_reaction": "amount_mol", "pressure_in_Pa": "inlet_pressure_Pa",
                   "pressure_out_Pa": "outlet_pressure_Pa", "reversible_work_input_J_mol": "ideal_work_input_J_mol",
                   "actual_work_input_J_mol": "actual_work_input_J_mol", "loss_J_mol": "lost_work_J_mol",
                   "heat_rejected_J_mol": "heat_rejected_J_mol", "entropy_generated_J_mol_K": "entropy_generation_J_mol_K"}
        for key, expected_key in mapping.items():
            audit.close(sid+"."+key, actual[key], want[expected_key])
    reaction = expected["reaction"]
    values = {"gross_reversible_reaction_work_J_mol": reaction["reversible_electrical_work_J_mol"],
              "standard_reaction_work_J_mol": expected["reference_net_work_J_mol"],
              "conditioning_reversible_work_input_J_mol": expected["ideal_work_input_J_mol"],
              "conditioning_actual_work_input_J_mol": expected["actual_work_input_J_mol"],
              "conditioning_loss_J_mol": expected["lost_work_J_mol"],
              "net_available_work_J_mol": expected["net_work_J_mol"],
              "cell_heat_rejected_J_mol": reaction["reversible_heat_rejected_J_mol"],
              "conditioning_heat_rejected_J_mol": expected["actual_work_input_J_mol"],
              "total_heat_rejected_J_mol": expected["total_heat_rejected_J_mol"],
              "entropy_generated_J_mol_K": expected["entropy_generation_J_mol_K"],
              "pressure_work_identity_J_mol": 0, "net_work_identity_J_mol": 0,
              "energy_balance_J_mol": 0, "entropy_balance_J_mol_K": 0}
    audit.equal("complete_work_heat_entropy", sorted(value["work_heat_entropy"]), sorted(values))
    for key, want in values.items():
        audit.close("work_heat_entropy."+key, value["work_heat_entropy"][key], want)
    audit.equal("mass_ledger", value["mass_ledger"], producer["mass_ledger"])
    audit.equal("physical_validation", value["physical_validation"], False)
    audit.equal("global_aircraft_feasibility", value["global_aircraft_feasibility"], "unknown")
    audit.equal("control_authority", value["control_authority"], "none")
    audit.equal("physical_uncertainty_model", value["arithmetic"]["physical_uncertainty_model"], None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--producer", type=Path, action="append", required=True)
    parser.add_argument("--consumer", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    oracle.require(hashlib.sha256(Path(oracle.__file__).read_bytes()).hexdigest() == ORACLE_SHA256,
                   "independent oracle source changed")
    card = oracle.read_reference(args.reference)
    audit = oracle.Audit()
    producers = {}
    for path in args.producer:
        raw = path.read_bytes()
        value = json.loads(raw)
        oracle.check_producer(value, card, audit)
        oracle.require(value["case_id"] not in producers, "duplicate producer case")
        producers[value["case_id"]] = (value, hashlib.sha256(raw).hexdigest())
    inputs = []
    for path in args.consumer:
        raw = path.read_bytes()
        value = json.loads(raw)
        producer, pin = producers[value["producer_case_id"]]
        check_consumer(value, producer, pin, card, audit)
        inputs.append({"name": path.name, "case_id": value["case_id"], "raw_sha256": hashlib.sha256(raw).hexdigest()})
    report = {"checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "oracle_sha256": ORACLE_SHA256, "reference_sha256": oracle.REFERENCE_SHA256,
              "consumer_inputs": inputs, "comparisons": audit.comparisons,
              "maximum_absolute_difference": str(audit.maximum_absolute_difference),
              "numerical_support": str(oracle.NUMERICAL_SUPPORT), "errors": audit.errors,
              "result": "PASS" if not audit.errors else "FAIL",
              "scope": "Independent data-only species/reaction/conditioning reconstruction; no project implementation imports, hardware performance or physical validation."}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    # Error diagnostics can include sets; represent those as sorted lists.
    print(json.dumps(report, sort_keys=True, allow_nan=False, default=lambda value: sorted(value)))
    if audit.errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
