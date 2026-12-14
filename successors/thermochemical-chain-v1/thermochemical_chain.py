"""Standard-state reaction artifacts to an explicit shaft-work/mass subledger.

This is a reference boundary, not a fuel-cell performance or installation
model. Exact rational arithmetic preserves the stated first/second-law and
open-system mass balances. Producer packages are never imported.
"""

import argparse
from decimal import (Context, Decimal, DivisionByZero, InvalidOperation,
                     Overflow, ROUND_HALF_EVEN, localcontext)
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

VERSION = "ae03/thermochemical-chain/1.0.0"
PRODUCER_VERSION = "en02/standard-thermodynamics/1.0.0"
DATASET = "nist-janaf-fourth-edition-298.15K-v1"
HERE = Path(__file__).resolve().parent
INPUT_BINDING_SHA256 = "c35bd4bc34667d00cd4200011bc520e89852244e1a08294e5d81c0294161dce5"
TEMPERATURE = F("298.15")
FARADAY = F("96485.3321233100184")
CONTEXT = Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999,
                  Emax=999999, capitals=1, clamp=0, flags=[],
                  traps=[InvalidOperation, DivisionByZero, Overflow])
KEYS = {f"{phase}-oxygen-{supply}" for phase in ("liquid", "ideal_gas")
        for supply in ("onboard", "external")}
TOKEN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def reject(value):
        raise ValueError("nonfinite JSON constant")
    result = json.loads(Path(path).read_text(), object_pairs_hook=pairs, parse_constant=reject)
    canonical(result)
    return result


def number(value):
    require(isinstance(value, str) and len(value) <= 160 and TOKEN.fullmatch(value),
            "bounded decimal string required")
    if "e" in value.lower():
        require(-200 <= int(value.lower().split("e")[1]) <= 200,
                "decimal exponent outside supported range")
    d = Decimal(value)
    require(len(d.as_tuple().digits) <= 100 and -200 <= d.as_tuple().exponent <= 200,
            "decimal precision/exponent outside supported range")
    result = F(d)
    require(abs(result) <= 10 ** 30, "quantity outside supported magnitude")
    return result


def ratio(value):
    if isinstance(value, dict):
        require(set(value) == {"numerator", "denominator"}, "explicit rational fields required")
        require(all(isinstance(v, str) and re.fullmatch(r"[0-9]{1,100}", v) for v in value.values()),
                "bounded nonnegative integer ratio required")
        require(int(value["denominator"]) > 0, "positive ratio denominator required")
        return F(int(value["numerator"]), int(value["denominator"]))
    return number(value)


def decimal(value):
    with localcontext(CONTEXT):
        result = Decimal(value.numerator) / Decimal(value.denominator)
        text = format(result, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def close(reported, expected):
    require(abs(number(reported) - expected) <= F(1, 10 ** 40) * max(1, abs(expected)),
            "producer arithmetic disagrees with independently recomputed reaction")


def reaction(payload, key):
    """Recompute the declared producer record from its per-species Hf/S data."""
    phase, supply = key.split("-oxygen-")
    require(payload["schema_version"] == PRODUCER_VERSION and payload["producer_project"] == "EN-02",
            "unsupported thermochemistry producer")
    require(payload["evidence_class"] == "sourced_standard_state_calculation", "unsupported producer evidence class")
    require(payload["dataset"]["dataset_id"] == DATASET, "unsupported thermochemistry dataset")
    require(re.fullmatch(r"[a-f0-9]{64}", payload["dataset"]["transcription_sha256"])
            and re.fullmatch(r"[a-f0-9]{64}", payload["producer_code_sha256"]), "producer hashes required")
    require(payload["uncertainty_status"] == "central_tabulated_values_only_no_uncertainty_model",
            "unsupported source uncertainty interpretation")
    require(number(payload["faraday_C_mol_exact"]) == FARADAY, "unsupported electron-charge constant")
    require(payload["conditions"] == {"temperature_K": "298.15", "standard_pressure_Pa": "100000",
            "activities": "unity", "gas_reference": "ideal_gas", "water_product_phase": phase},
            "unsupported standard-state conditions or phase")
    require(payload["reaction_basis"] == {"H2_consumed_mol": "1", "O2_consumed_mol": "0.5",
            "H2O_produced_mol": "1", "electron_mol": "2"}, "unsupported reaction/electron basis")
    product = "H2O_l" if phase == "liquid" else "H2O_g"
    ledger = payload["species_ledger"]
    require(isinstance(ledger, list) and len(ledger) == 3, "complete three-species reaction ledger required")
    rows = {r["species_id"]: r for r in ledger}
    require(set(rows) == {"H2_g", "O2_g", product}, "duplicate or unknown reaction species")
    masses, h, s = {}, F(0), F(0)
    for sid, coefficient in (("H2_g", F(-1)), ("O2_g", F(-1, 2)), (product, F(1))):
        row = rows[sid]
        require(row["role"] == ("reactant" if coefficient < 0 else "product"), "species role mismatch")
        require(row["phase"] == (phase if sid == product else "ideal_gas"), "species phase mismatch")
        require(number(row["moles"]) == abs(coefficient), "species stoichiometry mismatch")
        require(row["supply"] == (None if coefficient > 0 else "onboard" if sid == "H2_g" else supply),
                "reaction supply boundary mismatch")
        m = number(row["molar_mass_g_mol"])
        require(0 < m <= 100, "unsupported molecular-mass convention")
        close(row["mass_g"], abs(coefficient) * m)
        masses[sid] = m / 1000
        hf, entropy = number(row["standard_formation_enthalpy_J_mol"]), number(row["standard_entropy_J_mol_K"])
        require(abs(hf) <= 10 ** 7 and 0 < entropy <= 10 ** 4, "thermochemical values outside supported range")
        if coefficient < 0:
            require(hf == 0, "elemental standard formation enthalpy must use zero convention")
        h += coefficient * hf
        s += coefficient * entropy
    mh, mo, mw = masses["H2_g"], masses["O2_g"] / 2, masses[product]
    require(mh + mo == mw, "reactant/product mass does not close exactly")
    g = h - TEMPERATURE * s
    require(h < g < 0 and s < 0, "unsupported exothermic water-formation reference")
    expected = {"reaction_enthalpy_J_mol_water": h, "reaction_entropy_J_mol_water_K": s,
                "reaction_gibbs_J_mol_water": g, "reversible_electrical_work_J_mol_water": -g,
                "enthalpy_release_J_mol_water": -h, "reversible_heat_rejection_J_mol_water": -TEMPERATURE * s,
                "reversible_voltage_V": -g / (2 * FARADAY), "thermoneutral_voltage_V": -h / (2 * FARADAY)}
    for name, expected_value in expected.items():
        close(payload["thermodynamics"][name], expected_value)
    carried = mh + (mo if supply == "onboard" else 0)
    accounting = {"all_consumed_reactants_kg_per_mol_water": mw,
                  "onboard_consumed_reactants_kg_per_mol_water": carried,
                  "external_consumed_reactants_kg_per_mol_water": mw - carried,
                  "water_product_kg_per_mol_water": mw,
                  "reactant_product_mass_residual_kg_per_mol_water": F(0),
                  "reversible_electrical_Wh_per_kg_all_consumed_reactants": -g / 3600 / mw,
                  "reversible_electrical_Wh_per_kg_onboard_consumed_reactants": -g / 3600 / carried,
                  "enthalpy_release_Wh_per_kg_all_consumed_reactants": -h / 3600 / mw,
                  "enthalpy_release_Wh_per_kg_onboard_consumed_reactants": -h / 3600 / carried}
    for name, value in accounting.items():
        close(payload["mass_accounting"][name], value)
    return {"H": h, "S": s, "G": g, "hydrogen_kg_mol": mh, "oxygen_kg_mol": mo,
            "water_kg_mol": mw, "reactants": {sid: {k: v for k, v in rows[sid].items() if k != "supply"}
                                             for sid in ("H2_g", "O2_g")},
            "transcription": payload["dataset"]["transcription_sha256"], "code": payload["producer_code_sha256"]}


def evaluate(case, artifacts):
    require(hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == IMPLEMENTATION_SHA256,
            "consumer implementation changed after import")
    require(isinstance(case, dict) and set(case) == {"schema_version", "case_id", "conditions", "water_product_phase",
            "oxygen_supply", "product_retained_fraction", "efficiency", "drive_efficiency", "segments", "producer_payload_sha256"},
            "complete supported reference-chain case required")
    canonical(case); canonical(artifacts)
    require(case["schema_version"] == VERSION and isinstance(case["case_id"], str) and case["case_id"], "unsupported case identity/version")
    require(case["conditions"] == {"temperature_K": "298.15", "standard_pressure_Pa": "100000",
            "activities": "unity", "feed_state": "standard_gases", "heat_sink_temperature_K": "298.15"},
            "only the fixed standard-gas/reference heat-sink boundary is supported")
    require(isinstance(artifacts, dict) and set(artifacts) == KEYS and set(case["producer_payload_sha256"]) == KEYS,
            "all four registered immutable producer rows required")
    binding_path = HERE / "inputs/producer-bindings.json"
    require(hashlib.sha256(binding_path.read_bytes()).hexdigest() == INPUT_BINDING_SHA256,
            "consumer's immutable producer binding changed")
    binding = read(binding_path)
    for key in KEYS:
        require(digest(artifacts[key]) == case["producer_payload_sha256"][key]
                == binding["producer_payload_canonical_sha256"][key], "registered or pinned producer payload changed")
    reactions = {key: reaction(artifacts[key], key) for key in sorted(KEYS)}
    first = reactions[sorted(KEYS)[0]]
    for r in reactions.values():
        require(all(r[k] == first[k] for k in ("reactants", "hydrogen_kg_mol", "oxygen_kg_mol", "water_kg_mol", "transcription", "code")),
                "producer phase/supply rows do not share the same reactant/data basis")
    for phase in ("liquid", "ideal_gas"):
        a, b = reactions[phase + "-oxygen-onboard"], reactions[phase + "-oxygen-external"]
        require(all(a[k] == b[k] for k in ("H", "S", "G")), "supply bookkeeping changed reaction thermodynamics")
    require(case["water_product_phase"] in ("liquid", "ideal_gas") and case["oxygen_supply"] in ("onboard", "external"),
            "unsupported product phase or oxidizer source")
    selected = reactions[case["water_product_phase"] + "-oxygen-" + case["oxygen_supply"]]
    retained, drive = ratio(case["product_retained_fraction"]), ratio(case["drive_efficiency"])
    require(0 <= retained <= 1 and F(1, 10 ** 6) <= drive <= 1, "retention/drive ratio outside supported domain")
    eff = case["efficiency"]
    require(isinstance(eff, dict) and set(eff) == {"basis", "value"} and eff["basis"] in ("LHV", "HHV"), "explicit heating-value efficiency basis required")
    eta = ratio(eff["value"])
    require(F(1, 10 ** 6) <= eta <= 1, "efficiency outside supported reference range")
    basis = -reactions[("ideal_gas" if eff["basis"] == "LHV" else "liquid") + "-oxygen-onboard"]["H"]
    electric_per_mol = eta * basis
    require(electric_per_mol <= -selected["G"], "declared efficiency exceeds the phase-specific Gibbs-work bound")
    segments = case["segments"]
    require(isinstance(segments, list) and 1 <= len(segments) <= 256, "bounded complete power segments required")
    totals = {k: F(0) for k in ("duration_s", "shaft_J", "auxiliary_J", "dc_J")}
    rows, ids = [], set()
    for segment in segments:
        require(isinstance(segment, dict) and set(segment) == {"segment_id", "duration_s", "shaft_power_W", "auxiliary_power_W"}, "explicit segment boundary required")
        sid = segment["segment_id"]
        require(isinstance(sid, str) and sid and sid not in ids, "unique segment identity required")
        ids.add(sid)
        dt = number(segment["duration_s"])
        require(0 < dt <= 10 ** 6, "unsupported segment duration")
        energy = {}
        for field, name in (("shaft_power_W", "shaft_J"), ("auxiliary_power_W", "auxiliary_J")):
            values = segment[field]
            require(isinstance(values, list) and len(values) == 2, "linear endpoint power pair required")
            left, right = map(number, values)
            require(0 <= left <= 10 ** 9 and 0 <= right <= 10 ** 9, "nonnegative bounded power required")
            energy[name] = dt * (left + right) / 2
        energy["dc_J"] = energy["shaft_J"] / drive + energy["auxiliary_J"]
        start = totals["duration_s"]
        totals["duration_s"] += dt
        for name, value in energy.items():
            totals[name] += value
        rows.append({"segment_id": sid, "start_s": decimal(start), "end_s": decimal(totals["duration_s"]),
                     "duration_s": decimal(dt), **{k: decimal(v) for k, v in energy.items()},
                     "cumulative_dc_J": decimal(totals["dc_J"]), "cumulative_shaft_J": decimal(totals["shaft_J"])})
    extent = totals["dc_J"] / electric_per_mol
    mh, mo, mw = (selected[k] for k in ("hydrogen_kg_mol", "oxygen_kg_mol", "water_kg_mol"))
    onboard_oxygen = case["oxygen_supply"] == "onboard"
    initial = extent * (mh + (mo if onboard_oxygen else 0))
    mass_rows = []
    cumulative = F(0)
    for row in rows:
        # Use the exact unrounded integral again, never the serialized decimals.
        segment = segments[len(mass_rows)]
        dt = number(segment["duration_s"])
        shaft = dt * sum(map(number, segment["shaft_power_W"])) / 2
        aux = dt * sum(map(number, segment["auxiliary_power_W"])) / 2
        cumulative += (shaft / drive + aux) / electric_per_mol
        external_oxygen = F(0) if onboard_oxygen else cumulative * mo
        remaining_h = (extent - cumulative) * mh
        remaining_o = (extent - cumulative) * mo if onboard_oxygen else F(0)
        kept, expelled = cumulative * mw * retained, cumulative * mw * (1 - retained)
        current = remaining_h + remaining_o + kept
        residual = initial + external_oxygen - current - expelled
        require(residual == 0, "internal open-system mass balance failed")
        mass_rows.append({"segment_id": row["segment_id"], "time_s": row["end_s"], "extent_mol_water": decimal(cumulative),
                          "remaining_hydrogen_kg": decimal(remaining_h), "remaining_onboard_oxygen_kg": decimal(remaining_o),
                          "external_oxygen_uptake_kg": decimal(external_oxygen), "retained_water_kg": decimal(kept),
                          "expelled_water_kg": decimal(expelled), "onboard_reactive_inventory_kg": decimal(current),
                          "mass_residual_kg": decimal(residual)})
    reaction_enthalpy = -extent * selected["H"]
    maximum_work = -extent * selected["G"]
    cell_heat = reaction_enthalpy - totals["dc_J"]
    drive_heat = totals["shaft_J"] / drive - totals["shaft_J"]
    total_heat = cell_heat + drive_heat + totals["auxiliary_J"]
    exergy_destroyed = maximum_work - totals["shaft_J"]
    entropy_generated = total_heat / TEMPERATURE + extent * selected["S"]
    require(reaction_enthalpy == totals["shaft_J"] + total_heat and exergy_destroyed == TEMPERATURE * entropy_generated
            and entropy_generated >= 0, "internal energy/entropy balance failed")
    final = extent * mw * retained
    return {"schema_version": VERSION, "case_id": case["case_id"], "case_sha256": digest(case),
            "consumer_code_sha256": IMPLEMENTATION_SHA256, "producer_payload_sha256": dict(sorted(case["producer_payload_sha256"].items())),
            "producer_binding_file_sha256": INPUT_BINDING_SHA256,
            "producer_schema_version": PRODUCER_VERSION, "source_transcription_sha256": first["transcription"],
            "conditions": dict(case["conditions"]), "water_product_phase": case["water_product_phase"],
            "oxygen_supply": case["oxygen_supply"], "declared_efficiency_basis": eff["basis"],
            "declared_efficiency_boundary": "Fuel-cell DC output before the explicit drive and auxiliary loads, per completely reacted hydrogen.",
            "energy": {"shaft_J": decimal(totals["shaft_J"]), "dc_J": decimal(totals["dc_J"]),
                       "auxiliary_J": decimal(totals["auxiliary_J"]), "reaction_enthalpy_release_J": decimal(reaction_enthalpy),
                       "maximum_electrical_work_J": decimal(maximum_work), "cell_rejected_heat_J": decimal(cell_heat),
                       "drive_rejected_heat_J": decimal(drive_heat), "total_rejected_heat_J": decimal(total_heat),
                       "exergy_destroyed_J": decimal(exergy_destroyed), "entropy_generated_J_K": decimal(entropy_generated),
                       "energy_residual_J": "0", "entropy_exergy_residual_J": "0"},
            "mass": {"reacted_hydrogen_kg": decimal(extent * mh), "consumed_oxygen_kg": decimal(extent * mo),
                     "produced_water_kg": decimal(extent * mw), "all_consumed_reactants_kg": decimal(extent * (mh + mo)),
                     "initial_onboard_reactive_inventory_kg": decimal(initial), "final_onboard_reactive_inventory_kg": decimal(final),
                     "peak_onboard_reactive_inventory_kg": decimal(max(initial, final)),
                     "final_mass_residual_kg": "0"},
            "efficiency_limits": {"maximum_for_declared_basis": decimal(-selected["G"] / basis),
                                  "effective_HHV_efficiency": decimal(electric_per_mol / -reactions["liquid-oxygen-onboard"]["H"]),
                                  "effective_LHV_efficiency": decimal(electric_per_mol / -reactions["ideal_gas-oxygen-onboard"]["H"])},
            "electrical_segments": rows, "mass_trajectory": mass_rows,
            "arithmetic": "Exact rational core; decimal outputs rounded to70significant digits; balance residuals checked exactly.",
            "boundary": "All loaded reactants consumed, no reserve/leakage/unreacted fuel; external pure standard-state O2 is not actualair. Product retention is an explicit mass-inventory assumption.",
            "physical_validation": False, "global_aircraft_feasibility": "unknown",
            "excluded": ["No tank, storage/conditioning, compressor, coolant, structure or installed-system mass/volume model.",
                         "No LH2 feeding, actualair partial pressure, Nernst correction, startup/ramp, power-density, kinetics or measured fuel-cell performance.",
                         "All heat is rejected at the298.15K reference bath; no useful-heat credit or validated thermal-system sizing.",
                         "Ideal-gas water is a hypothetical reference at these conditions, not stable1bar steam operation.",
                         "Source precision is not metrology; central values have no uncertainty distribution or population interpretation."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, required=True, help="Directory of the four named JSON payloads, or a JSON object keyed by payload ID")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    artifacts = ({key: read(args.artifacts / (key + ".json")) for key in sorted(KEYS)}
                 if args.artifacts.is_dir() else read(args.artifacts))
    result = evaluate(read(args.case), artifacts)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False); stream.write("\n")


if __name__ == "__main__":
    main()
