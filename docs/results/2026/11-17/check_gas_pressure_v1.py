"""Independent data-only Shomate/pressure-work oracles; never import project code."""

import argparse
from copy import deepcopy
from decimal import (Context, Decimal, DivisionByZero, Inexact, InvalidOperation,
                     Overflow, ROUND_HALF_EVEN, ROUND_UP, localcontext)
from fractions import Fraction
from functools import wraps
import hashlib
import json
from pathlib import Path

REFERENCE_SHA256 = "b7572fcab0ab06146c669eac1f6fd7bdfbb74d172fc54546f2e048381052379e"
CONTEXT = Context(prec=80, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                  capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])
SPECIES = ("H2_g", "O2_g", "H2O_g")
NU = {"H2_g": Decimal(-1), "O2_g": Decimal("-0.5"), "H2O_g": Decimal(1)}
NUMERICAL_SUPPORT = Decimal("1e-50")
PROFILES = {
    "reference": ("100000", "100000", "100000"),
    "all_low": ("10000", "10000", "10000"),
    "all_high": ("1000000", "1000000", "1000000"),
    "hydrogen_high": ("1000000", "100000", "100000"),
    "oxygen_high": ("100000", "1000000", "100000"),
    "water_high": ("100000", "100000", "1000000"),
}


def private(function):
    @wraps(function)
    def guarded(*args, **kwargs):
        with localcontext(CONTEXT):
            return function(*args, **kwargs)
    return guarded


def require(condition, message):
    if not condition:
        raise ValueError(message)


def decimal(value):
    require(type(value) in (str, int, Decimal), "explicit decimal value required")
    answer = Decimal(value)
    require(answer.is_finite(), "finite decimal required")
    return answer


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read_reference(path):
    raw = Path(path).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == REFERENCE_SHA256, "independent reference pin differs")
    return json.loads(raw)


def branch(card, species, temperature):
    temperature = decimal(temperature)
    require(500 <= temperature <= 1000, "common500-1000K domain required")
    selected = card["species"][species]["branches"]
    return selected[1] if species == "O2_g" and temperature >= 700 else selected[0]


def rational_properties(coefficients, temperature):
    """Exact polynomial in kelvin, independent of the producer's t powers."""
    a, b, c, d, e, f, _, h = (Fraction(coefficients[key]) for key in "ABCDEFGH")
    t = Fraction(temperature)
    cp = a + b*t/1000 + c*t**2/10**6 + d*t**3/10**9 + e*10**6/t**2
    enthalpy = a*t + b*t**2/2000 + c*t**3/3000000 + d*t**4/4000000000 - e*10**6/t + 1000*f
    anchor = 1000*h
    return cp, enthalpy, anchor, enthalpy-anchor


def rational_to_decimal(value):
    return Decimal(value.numerator)/Decimal(value.denominator)


@private
def entropy(coefficients, temperature):
    a, b, c, d, e, _, g, _ = (decimal(coefficients[key]) for key in "ABCDEFGH")
    t = decimal(temperature)
    return (a*(t/1000).ln() + b*t/1000 + c*t*t/2000000 + d*t**3/3000000000
            - e*500000/(t*t) + g)


@private
def cp_integrals(coefficients, lower, upper):
    """Closed integrals of Cp dT and Cp/T dT, in J/mol and J/(mol K)."""
    a, b, c, d, e = (decimal(coefficients[key]) for key in "ABCDE")
    low, high = decimal(lower), decimal(upper)
    require(0 < low <= high, "positive ordered integration limits required")
    dh = (a*(high-low) + b*(high**2-low**2)/2000 + c*(high**3-low**3)/3000000
          + d*(high**4-low**4)/4000000000 - e*1000000*(1/high-1/low))
    ds = (a*(high/low).ln() + b*(high-low)/1000 + c*(high**2-low**2)/2000000
          + d*(high**3-low**3)/3000000000 - e*500000*(1/high**2-1/low**2))
    return dh, ds


@private
def species_properties(card, species, temperature):
    selected = branch(card, species, temperature)
    coeff = selected["coefficients"]
    cp, h, anchor, increment = rational_properties(coeff, str(temperature))
    return {"cp_J_mol_K": rational_to_decimal(cp), "h_J_mol": rational_to_decimal(h),
            "h_reference_298_J_mol": rational_to_decimal(anchor),
            "h_increment_J_mol": rational_to_decimal(increment),
            "s_standard_J_mol_K": entropy(coeff, temperature),
            "coefficient_branch_id": selected["branch_id"], "coefficient_source_sha256": digest(selected)}


@private
def thermodynamics(card, temperature, pressures):
    t = decimal(temperature)
    require(500 <= t <= 1000, "common500-1000K domain required")
    require(set(pressures) == set(SPECIES), "complete species pressures required")
    require(all(10000 <= decimal(pressures[s]) <= 1000000 for s in SPECIES), "pressure range required")
    p0 = decimal(card["standard_pressure_Pa"])
    require(p0 == 100000, "onebar reference required")
    r = decimal(card["constants"]["R_J_mol_K"])
    faraday = decimal(card["constants"]["F_C_mol"])
    species = {}
    for identity in SPECIES:
        values = species_properties(card, identity, t)
        activity = decimal(pressures[identity])/p0
        values.update(activity=activity, ln_activity=activity.ln())
        values["s_actual_J_mol_K"] = values["s_standard_J_mol_K"]-r*activity.ln()
        values["chemical_potential_J_mol"] = values["h_J_mol"]-t*values["s_actual_J_mol_K"]
        species[identity] = values
    dh = sum((NU[s]*species[s]["h_J_mol"] for s in SPECIES), Decimal(0))
    s0 = sum((NU[s]*species[s]["s_standard_J_mol_K"] for s in SPECIES), Decimal(0))
    lnq = sum((NU[s]*species[s]["ln_activity"] for s in SPECIES), Decimal(0))
    actual_s = s0-r*lnq
    g0, dg = dh-t*s0, dh-t*actual_s
    reaction = {"delta_h_J_mol": dh, "delta_s_standard_J_mol_K": s0,
                "delta_s_actual_J_mol_K": actual_s, "delta_g_standard_J_mol": g0,
                "delta_g_J_mol": dg, "reversible_electrical_work_J_mol": -dg,
                "reversible_heat_rejected_J_mol": -t*actual_s, "enthalpy_release_J_mol": -dh,
                "reversible_voltage_V": -dg/(2*faraday), "thermoneutral_voltage_V": -dh/(2*faraday),
                "ln_reaction_quotient": lnq, "pressure_gibbs_correction_J_mol": r*t*lnq,
                "stoichiometric_mu_sum_J_mol": sum((NU[s]*species[s]["chemical_potential_J_mol"]
                                                     for s in SPECIES), Decimal(0))}
    return {"species": species, "reaction": reaction}


@private
def conditioning(card, temperature, pressures, eta_compression, eta_expansion):
    t = decimal(temperature)
    ec, ee = decimal(eta_compression), decimal(eta_expansion)
    require(0 < ec <= 1 and 0 < ee <= 1, "work efficiencies within(0,1] required")
    properties = thermodynamics(card, t, pressures)
    p0, r = decimal(card["standard_pressure_Pa"]), decimal(card["constants"]["R_J_mol_K"])
    legs = []
    for s in SPECIES:
        amount = abs(NU[s])
        incoming, outgoing = (p0, decimal(pressures[s])) if NU[s] < 0 else (decimal(pressures[s]), p0)
        ideal = amount*r*t*(outgoing/incoming).ln()
        actual = ideal/ec if ideal > 0 else ee*ideal
        legs.append({"species_id": s, "amount_mol": amount, "inlet_pressure_Pa": incoming,
                     "outlet_pressure_Pa": outgoing, "ideal_work_input_J_mol": ideal,
                     "actual_work_input_J_mol": actual, "lost_work_J_mol": actual-ideal,
                     "heat_rejected_J_mol": actual, "entropy_generation_J_mol_K": (actual-ideal)/t})
    ideal = sum((leg["ideal_work_input_J_mol"] for leg in legs), Decimal(0))
    actual = sum((leg["actual_work_input_J_mol"] for leg in legs), Decimal(0))
    loss = actual-ideal
    reaction = properties["reaction"]
    return {"legs": legs, "ideal_work_input_J_mol": ideal, "actual_work_input_J_mol": actual,
            "lost_work_J_mol": loss, "net_work_J_mol": reaction["reversible_electrical_work_J_mol"]-actual,
            "total_heat_rejected_J_mol": reaction["reversible_heat_rejected_J_mol"]+actual,
            "entropy_generation_J_mol_K": loss/t, "reference_net_work_J_mol": -reaction["delta_g_standard_J_mol"],
            "reaction": reaction}


class Audit:
    def __init__(self):
        self.comparisons = 0
        self.maximum_absolute_difference = Decimal(0)
        self.errors = []

    @private
    def close(self, path, actual, expected):
        difference = abs(decimal(actual)-decimal(expected))
        self.comparisons += 1
        self.maximum_absolute_difference = max(self.maximum_absolute_difference, difference)
        if difference > NUMERICAL_SUPPORT:
            self.errors.append({"path": path, "difference": str(difference), "support": str(NUMERICAL_SUPPORT)})

    def equal(self, path, actual, expected):
        self.comparisons += 1
        if actual != expected:
            self.errors.append({"path": path, "actual": actual, "expected": expected})


@private
def check_producer(value, card, audit):
    audit.equal("payload_id", value["payload_id"], digest({k:v for k,v in value.items() if k != "payload_id"}))
    audit.equal("units", value["units"], card["units"])
    audit.equal("schema_version", value["schema_version"], "en02/gas-thermodynamics/1.0.0")
    audit.equal("reference_card_sha256", value["source"]["reference_card_sha256"], REFERENCE_SHA256)
    audit.equal("empirical_validation", value["empirical_validation"], False)
    audit.equal("control_authority", value["control_authority"], "none")
    conditions = value["conditions"]
    audit.equal("gas_model", conditions["gas_model"], "pure_ideal_gas_reservoirs")
    audit.equal("phase", conditions["water_product_phase"], "ideal_gas")
    audit.close("standard_pressure_Pa", conditions["standard_pressure_Pa"], "100000")
    expected = thermodynamics(card, conditions["temperature_K"], conditions["species_pressures_Pa"])
    rows = {row["species_id"]: row for row in value["species_ledger"]}
    audit.equal("species_coverage", list(rows), list(SPECIES))
    audit.equal("species_denominator", len(value["species_ledger"]), 3)
    for identity in SPECIES:
        row = rows[identity]
        selected = branch(card, identity, decimal(conditions["temperature_K"]))
        audit.equal(identity+".coefficients", row["shomate_coefficients"], selected["coefficients"])
        for field, want in expected["species"][identity].items():
            if field.startswith("coefficient_"):
                audit.equal(identity+"."+field, row[field], want)
            else:
                audit.close(identity+"."+field, row[field], want)
        audit.close(identity+".nu", row["stoichiometric_coefficient"], NU[identity])
        audit.close(identity+".molar_mass", row["molar_mass_g_mol"], card["species"][identity]["molar_mass_g_mol"])
    for field, want in expected["reaction"].items():
        audit.close("reaction."+field, value["reaction"][field], want)
    audit.close("consumed_mass", value["mass_ledger"]["all_consumed_reactants_g"], "18.01528")
    audit.close("product_mass", value["mass_ledger"]["H2O_product_g"], "18.01528")
    audit.close("mass_residual", value["mass_ledger"]["mass_residual_g"], 0)


@private
def development_oracles(card, audit):
    constants = card["constants"]
    audit.close("R_defining_constants", decimal(constants["N_A_mol_inv"])*decimal(constants["k_B_J_K"]),
                constants["R_J_mol_K"])
    audit.close("F_defining_constants", decimal(constants["N_A_mol_inv"])*decimal(constants["elementary_charge_C"]),
                constants["F_C_mol"])
    intervals = (("H2_g", 550, 650), ("O2_g", 550, 650), ("O2_g", 750, 950), ("H2O_g", 550, 950))
    for identity, low, high in intervals:
        selected = branch(card, identity, Decimal(low))
        dh, ds = cp_integrals(selected["coefficients"], low, high)
        before, after = (species_properties(card, identity, t) for t in (low, high))
        audit.close(identity+".Cp_integral", dh, after["h_J_mol"]-before["h_J_mol"])
        audit.close(identity+".Cp_over_T_integral", ds, after["s_standard_J_mol_K"]-before["s_standard_J_mol_K"])
    jumps = {}
    for item in card["species"]["O2_g"]["branches"]:
        cp, h, _, _ = rational_properties(item["coefficients"], "700")
        jumps[item["branch_id"]] = {"cp": rational_to_decimal(cp), "h": rational_to_decimal(h),
                                    "s": entropy(item["coefficients"], "700")}
    lower, upper = jumps["O2-100-700"], jumps["O2-700-2000"]
    jump = {key: upper[key]-lower[key] for key in lower}
    require(jump["h"] != 0 and jump["s"] != 0, "retain the published nonzero O2 fit jumps")
    left_h, left_s = cp_integrals(card["species"]["O2_g"]["branches"][0]["coefficients"], 600, 700)
    right_h, right_s = cp_integrals(card["species"]["O2_g"]["branches"][1]["coefficients"], 700, 800)
    left, right = (species_properties(card, "O2_g", t) for t in (600, 800))
    audit.close("O2.cross_branch_H_includes_jump", left_h+jump["h"]+right_h, right["h_J_mol"]-left["h_J_mol"])
    audit.close("O2.cross_branch_S_includes_jump", left_s+jump["s"]+right_s, right["s_standard_J_mol_K"]-left["s_standard_J_mol_K"])
    factors = {"reference": "0", "all_low": ".55", "all_high": ".575", "hydrogen_high": ".25",
               "oxygen_high": ".125", "water_high": ".2"}
    x = decimal(constants["R_J_mol_K"])*600*Decimal(10).ln()
    for profile, values in PROFILES.items():
        pressures = dict(zip(SPECIES, values))
        ideal, lossy = (conditioning(card, 600, pressures, eta, eta) for eta in ("1", ".8"))
        audit.close(profile+".ideal_pressure_neutrality", ideal["net_work_J_mol"], ideal["reference_net_work_J_mol"])
        audit.close(profile+".directional_loss_oracle", lossy["lost_work_J_mol"], decimal(factors[profile])*x)
        audit.close(profile+".heat_work", lossy["net_work_J_mol"]+lossy["total_heat_rejected_J_mol"],
                    -lossy["reaction"]["delta_h_J_mol"])
        audit.close(profile+".lost_work_net", lossy["net_work_J_mol"],
                    lossy["reference_net_work_J_mol"]-lossy["lost_work_J_mol"])
        require(all(leg["lost_work_J_mol"] >= 0 for leg in lossy["legs"]), "nonnegative per-leg entropy production")
    expected = thermodynamics(card, 600, dict(zip(SPECIES, PROFILES["reference"])))
    hostile = Context(prec=3, rounding=ROUND_UP, Emin=-2, Emax=2, capitals=0, clamp=1,
                      flags=[], traps=[Inexact, InvalidOperation, Overflow])
    with localcontext(hostile):
        require(thermodynamics(card, 600, dict(zip(SPECIES, PROFILES["reference"]))) == expected,
                "checker numeric context leaked")
    return {"classification": "Manufactured identities and nonregistered600K oracles, not the18case main matrix",
            "oxygen700_upper_minus_lower": {key: str(value) for key,value in jump.items()},
            "private_context_hostile_caller": "PASS", "new_physical_observations": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--producer", type=Path, action="append", default=[])
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    card = read_reference(args.reference)
    audit = Audit()
    development = development_oracles(card, audit) if args.development else None
    inputs = []
    for path in args.producer:
        raw = path.read_bytes()
        value = json.loads(raw)
        check_producer(value, card, audit)
        inputs.append({"name": path.name, "raw_sha256": hashlib.sha256(raw).hexdigest(), "case_id": value["case_id"]})
    report = {"checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "reference_sha256": REFERENCE_SHA256, "producer_inputs": inputs,
              "comparisons": audit.comparisons, "maximum_absolute_difference": str(audit.maximum_absolute_difference),
              "numerical_support": str(NUMERICAL_SUPPORT), "errors": audit.errors,
              "development": development, "result": "PASS" if not audit.errors else "FAIL",
              "scope": "Data-only independent reference arithmetic; no producer/consumer imports, main matrix execution, physical validity or rights grant."}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    if audit.errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
