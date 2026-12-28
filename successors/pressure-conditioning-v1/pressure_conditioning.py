"""Signed work/heat of an isothermal ideal-gas reaction and pressure cycle.

This consumes explicitly pinned data only. It is neither a fuel-cell performance
model nor a native propulsion/aircraft feasibility or hardware model.
"""

from copy import deepcopy
from decimal import Context, Decimal, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

VERSION = "ae03/pressure-conditioning/1.0.0"
SOURCE_VERSION = "en02/gas-thermodynamics/1.0.0"
HERE = Path(__file__).resolve().parent
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
CONTRACT_SHA256 = "711189baf5990e17e8e0686b1036666696e59f99fcf30aec74296659a6c30eff"
SPECIES = ("H2_g", "O2_g", "H2O_g")
BASIS = {"H2_consumed_mol": "1", "O2_consumed_mol": "0.5", "H2O_produced_mol": "1", "electron_mol": "2"}
UNITS = {"temperature": "K", "pressure": "Pa", "molar_energy": "J/mol", "molar_entropy": "J/(mol K)",
         "molar_mass": "g/mol", "voltage": "V"}
WORK_PROFILES = {"reversible": {"compression": "1", "expansion": "1"},
                 "lossy": {"compression": "0.8", "expansion": "0.8"}}
CONTEXT = Context(prec=70, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                  capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])
TOKEN = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z", re.ASCII)
RELATIVE_ROUND_SUPPORT = Decimal("1e-60")
MAX_PAYLOAD_BYTES = 256_000


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()), "complete exact record fields required")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def raw_sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_json(raw):
    require(type(raw) is bytes and len(raw) <= MAX_PAYLOAD_BYTES, "bounded raw JSON bytes required")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    result = json.loads(raw, object_pairs_hook=unique)
    canonical(result)
    return result


def num(value):
    require(type(value) is str and len(value) <= 128 and TOKEN.fullmatch(value), "bounded finite decimal string required")
    answer = Decimal(value)
    require(answer.is_finite() and answer.copy_abs() <= Decimal("1e30"), "unsupported numeric magnitude")
    return answer


def rational(value):
    return F(num(value))


def d(value):
    return Decimal(value.numerator)/Decimal(value.denominator) if isinstance(value, F) else Decimal(value)


def text(value):
    require(value.is_finite(), "nonfinite result")
    if value == 0:
        return "0"
    result = format(+value, "f")
    return result.rstrip("0").rstrip(".") if "." in result else result


def near(actual, expected, label):
    require(abs(actual-expected) <= RELATIVE_ROUND_SUPPORT*max(Decimal(1), abs(expected)),
            "independent thermodynamic arithmetic differs: "+label)


def source_contract(supplied=None):
    require(raw_sha(Path(__file__).read_bytes()) == IMPLEMENTATION_SHA256, "loaded consumer source changed")
    raw = (HERE/"input-contract.json").read_bytes()
    require(CONTRACT_SHA256 is not None and raw_sha(raw) == CONTRACT_SHA256, "unregistered or changed source contract")
    registered = strict_json(raw)
    if supplied is not None:
        require(digest(supplied) == digest(registered), "caller contract cannot override registered source/data")
    return registered


def shomate(branch, temperature):
    """Independent rational polynomial evaluation plus private Decimal log."""
    require(num(branch["temperature_min_K"]) <= temperature <= num(branch["temperature_max_K"]), "Shomate extrapolation refused")
    a, b, c, e_d, e, f, g, h = (rational(branch["coefficients"][key]) for key in "ABCDEFGH")
    t = F(temperature)/1000
    cp = a+b*t+c*t**2+e_d*t**3+e/t**2
    increment = 1000*(a*t+b*t**2/2+c*t**3/3+e_d*t**4/4-e/t+f-h)
    entropy = d(a)*d(t).ln()+d(b*t+c*t**2/2+e_d*t**3/3-e/(2*t**2)+g)
    return {"cp_J_mol_K": d(cp), "h_reference_298_J_mol": d(1000*h),
            "h_increment_J_mol": d(increment), "h_J_mol": d(1000*h+increment), "s_standard_J_mol_K": entropy}


def verify_payload(payload, contract):
    fields(payload, "schema_version case_id conditions units reaction_basis species_ledger reaction constants mass_ledger source evidence_class empirical_validation control_authority limits payload_id")
    require(payload["schema_version"] == SOURCE_VERSION and payload["units"] == UNITS and payload["reaction_basis"] == BASIS,
            "unsupported producer version, units or reaction basis")
    require(payload["payload_id"] == digest({k: v for k, v in payload.items() if k != "payload_id"}), "producer payload identity changed")
    require(payload["source"] == contract["producer_source"], "unregistered producer implementation or reference")
    require(payload["evidence_class"] == "sourced_ideal_gas_calculation" and payload["empirical_validation"] is False and
            payload["control_authority"] == "none", "unsupported evidence or authority")
    require(type(payload["limits"]) is list and payload["limits"] and
            all(type(item) is str and item for item in payload["limits"]), "producer limitations required")
    require(payload["case_id"] in contract["requests"], "unregistered producer case")
    expected = contract["requests"][payload["case_id"]]
    require(payload["conditions"] == expected["conditions"], "registered gas conditions changed")
    temperature = num(payload["conditions"]["temperature_K"])
    card = contract["reference_card"]
    constants = {key: card["constants"][key] for key in ("F_C_mol", "R_J_mol_K", "electron_mol")}
    require(payload["constants"] == constants, "fixed constants differ")
    r, faraday = num(constants["R_J_mol_K"]), num(constants["F_C_mol"])
    require(num(constants["electron_mol"]) == 2 and
            rational(card["constants"]["N_A_mol_inv"])*rational(card["constants"]["k_B_J_K"]) == rational(constants["R_J_mol_K"]) and
            rational(card["constants"]["N_A_mol_inv"])*rational(card["constants"]["elementary_charge_C"]) == rational(constants["F_C_mol"]),
            "exact SI constant identities differ")
    rows = payload["species_ledger"]
    require(type(rows) is list and [row["species_id"] for row in rows] == list(SPECIES), "three ordered species rows required")
    delta_h = delta_s0 = delta_s = mu_sum = lnq = Decimal(0)
    mass_in = mass_out = F(0)
    atoms, verified = {}, []
    for sid, row in zip(SPECIES, rows):
        fields(row, "species_id stoichiometric_coefficient phase moles_per_mol_reaction molar_mass_g_mol coefficient_branch_id source_temperature_range_K shomate_coefficients cp_J_mol_K h_reference_298_J_mol h_increment_J_mol h_J_mol s_standard_J_mol_K s_actual_J_mol_K chemical_potential_J_mol activity ln_activity coefficient_source_sha256 source_url")
        spec = card["species"][sid]
        branch = spec["branches"][1 if sid == "O2_g" and temperature >= 700 else 0]
        require(row["coefficient_branch_id"] == branch["branch_id"] and row["coefficient_source_sha256"] == digest(branch) and
                row["shomate_coefficients"] == branch["coefficients"] and row["source_url"] == branch["source_url"] and
                row["source_temperature_range_K"] == {"minimum": branch["temperature_min_K"], "maximum": branch["temperature_max_K"]},
                "registered coefficient branch/source differs")
        require(all(row[key] == spec[key] for key in ("stoichiometric_coefficient", "phase", "moles_per_mol_reaction", "molar_mass_g_mol")),
                "species mass, phase or stoichiometry differs")
        nu = num(spec["stoichiometric_coefficient"])
        require(abs(nu) == num(spec["moles_per_mol_reaction"]) and spec["phase"] == "ideal_gas", "fixed gas stoichiometry differs")
        props = shomate(branch, temperature)
        require(props["cp_J_mol_K"] > 0, "unsupported nonpositive heat capacity")
        activity = num(payload["conditions"]["species_pressures_Pa"][sid])/num(card["standard_pressure_Pa"])
        log_activity = activity.ln()
        actual_s = props["s_standard_J_mol_K"]-r*log_activity
        chemical = props["h_J_mol"]-temperature*actual_s
        props.update(activity=activity, ln_activity=log_activity, s_actual_J_mol_K=actual_s, chemical_potential_J_mol=chemical)
        for name, value in props.items():
            near(num(row[name]), value, sid+"/"+name)
        delta_h += nu*props["h_J_mol"]
        delta_s0 += nu*props["s_standard_J_mol_K"]
        delta_s += nu*actual_s
        mu_sum += nu*chemical
        lnq += nu*log_activity
        signed_mass = rational(spec["stoichiometric_coefficient"])*rational(spec["molar_mass_g_mol"])
        if signed_mass < 0:
            mass_in -= signed_mass
        else:
            mass_out += signed_mass
        for atom, count in spec["atoms"].items():
            atoms[atom] = atoms.get(atom, F(0))+rational(spec["stoichiometric_coefficient"])*rational(count)
        verified.append({"species_id": sid, "coefficient_branch_id": branch["branch_id"],
                         "coefficient_source_sha256": digest(branch), **{key: text(value) for key, value in props.items()}})
    require(mass_in == mass_out and not any(atoms.values()), "complete atom/mass balance differs")
    standard_g = delta_h-temperature*delta_s0
    gibbs = delta_h-temperature*delta_s
    near(gibbs, standard_g+r*temperature*lnq, "Gibbs activity correction")
    near(gibbs, mu_sum, "stoichiometric chemical potentials")
    expected_reaction = {"delta_h_J_mol": delta_h, "delta_s_standard_J_mol_K": delta_s0, "delta_s_actual_J_mol_K": delta_s,
        "delta_g_standard_J_mol": standard_g, "delta_g_J_mol": gibbs, "reversible_electrical_work_J_mol": -gibbs,
        "reversible_heat_rejected_J_mol": -temperature*delta_s, "enthalpy_release_J_mol": -delta_h,
        "reversible_voltage_V": -gibbs/(2*faraday), "thermoneutral_voltage_V": -delta_h/(2*faraday),
        "ln_reaction_quotient": lnq, "pressure_gibbs_correction_J_mol": r*temperature*lnq,
        "stoichiometric_mu_sum_J_mol": mu_sum}
    require(set(payload["reaction"]) == set(expected_reaction), "complete reaction ledger required")
    for name, value in expected_reaction.items():
        near(num(payload["reaction"][name]), value, name)
    mass = payload["mass_ledger"]
    fields(mass, "H2_consumed_g O2_consumed_g all_consumed_reactants_g H2O_product_g mass_residual_g mass_convention")
    expected_mass = {"H2_consumed_g": rational(card["species"]["H2_g"]["molar_mass_g_mol"]),
                     "O2_consumed_g": rational(card["species"]["O2_g"]["molar_mass_g_mol"])/2,
                     "all_consumed_reactants_g": mass_in, "H2O_product_g": mass_out, "mass_residual_g": F(0)}
    require(mass["mass_convention"] == card["mass_convention"] and all(rational(mass[key]) == value for key, value in expected_mass.items()),
            "complete consumed-reactant/product mass convention differs")
    return expected_reaction, verified


def conditioning_leg(species_id, moles, temperature, inlet, outlet, gas_constant, efficiencies):
    """Signed work input; negative input is recovered expansion work."""
    require(all(Decimal(0) < num(efficiencies[key]) <= 1 for key in ("compression", "expansion")),
            "isothermal work efficiencies must lie in (0,1]")
    require(min(moles, temperature, inlet, outlet, gas_constant) > 0, "positive conditioning inputs required")
    reversible = moles*gas_constant*temperature*(outlet/inlet).ln()
    if reversible > 0:
        mode, efficiency = "compression", num(efficiencies["compression"])
        actual = reversible/efficiency
    elif reversible < 0:
        mode, efficiency = "expansion", num(efficiencies["expansion"])
        actual = efficiency*reversible
    else:
        mode, efficiency, actual = "unchanged", None, Decimal(0)
    loss = actual-reversible
    require(loss >= 0, "conditioning loss must be nonnegative")
    return {"species_id": species_id, "moles_per_mol_reaction": text(moles), "mode": mode,
            "pressure_in_Pa": text(inlet), "pressure_out_Pa": text(outlet),
            "authored_isothermal_work_efficiency": text(efficiency) if efficiency is not None else None,
            "reversible_work_input_J_mol": text(reversible), "actual_work_input_J_mol": text(actual),
            "loss_J_mol": text(loss), "heat_rejected_J_mol": text(actual),
            "entropy_generated_J_mol_K": text(loss/temperature)}


def evaluate(raw, expected_raw_sha256, work_profile, source_contract_data=None):
    """Consume exact externally pinned data under the immutable source contract.

    The SHA must come from the registered producer handoff; computing a SHA
    from an arbitrary packet does not authenticate its provenance declarations.
    """
    require(type(expected_raw_sha256) is str and re.fullmatch("[a-f0-9]{64}", expected_raw_sha256), "externally trusted raw SHA required")
    require(type(raw) is bytes and len(raw) <= MAX_PAYLOAD_BYTES and raw_sha(raw) == expected_raw_sha256, "producer raw payload binding differs")
    require(type(work_profile) is str and work_profile in WORK_PROFILES, "registered authored work profile required")
    with localcontext(CONTEXT.copy()):
        contract = source_contract(source_contract_data)
        payload = strict_json(raw)
        try:
            reaction, species = verify_payload(payload, contract)
            temperature = num(payload["conditions"]["temperature_K"])
            r, p0 = num(payload["constants"]["R_J_mol_K"]), num(payload["conditions"]["standard_pressure_Pa"])
            pressure = payload["conditions"]["species_pressures_Pa"]
            efficiencies = WORK_PROFILES[work_profile]
            legs = [conditioning_leg(sid, n, temperature, pin, pout, r, efficiencies)
                    for sid, n, pin, pout in (("H2_g", Decimal(1), p0, num(pressure["H2_g"])),
                        ("O2_g", Decimal("0.5"), p0, num(pressure["O2_g"])),
                        ("H2O_g", Decimal(1), num(pressure["H2O_g"]), p0))]
            reversible = sum((num(leg["reversible_work_input_J_mol"]) for leg in legs), Decimal(0))
            actual = sum((num(leg["actual_work_input_J_mol"]) for leg in legs), Decimal(0))
            loss = sum((num(leg["loss_J_mol"]) for leg in legs), Decimal(0))
            gross, standard = -reaction["delta_g_J_mol"], -reaction["delta_g_standard_J_mol"]
            net = gross-actual
            cell_heat = -temperature*reaction["delta_s_actual_J_mol_K"]
            total_heat = cell_heat+actual
            entropy = loss/temperature
            residuals = {"pressure_work_identity_J_mol": gross-standard-reversible,
                         "net_work_identity_J_mol": net-(standard-loss),
                         "energy_balance_J_mol": -reaction["delta_h_J_mol"]-net-total_heat,
                         "entropy_balance_J_mol_K": reaction["delta_s_standard_J_mol_K"]+total_heat/temperature-entropy}
            for name, value in residuals.items():
                near(value, Decimal(0), name)
            near(actual-reversible, loss, "sum conditioning losses")
            if work_profile == "reversible":
                near(net, standard, "reversible closed-pressure invariance")
            result = {"schema_version": VERSION, "case_id": payload["case_id"]+"-"+work_profile,
                "producer_case_id": payload["case_id"], "work_profile": work_profile, "status": "reference_balance_computed",
                "producer_payload_raw_sha256": expected_raw_sha256, "producer_payload_id": payload["payload_id"],
                "producer_source": deepcopy(payload["source"]), "input_contract_sha256": CONTRACT_SHA256,
                "consumer_code_sha256": IMPLEMENTATION_SHA256, "conditions": deepcopy(payload["conditions"]),
                "external_boundary": "Pure separated reactant reservoirs and returned gas product at the same T and 100000 Pa; no feed heating.",
                "authored_isothermal_work_efficiencies": deepcopy(efficiencies), "verified_species": species,
                "verified_reaction": {key: text(value) for key, value in reaction.items()},
                "conditioning_legs": legs, "work_heat_entropy": {key: text(value) for key, value in {
                    "gross_reversible_reaction_work_J_mol": gross, "standard_reaction_work_J_mol": standard,
                    "conditioning_reversible_work_input_J_mol": reversible, "conditioning_actual_work_input_J_mol": actual,
                    "conditioning_loss_J_mol": loss, "net_available_work_J_mol": net,
                    "cell_heat_rejected_J_mol": cell_heat, "conditioning_heat_rejected_J_mol": actual,
                    "total_heat_rejected_J_mol": total_heat, "entropy_generated_J_mol_K": entropy, **residuals}.items()},
                "mass_ledger": deepcopy(payload["mass_ledger"]), "evidence_class": "sourced_ideal_gas_reference_and_authored_work_losses",
                "physical_validation": False, "global_aircraft_feasibility": "unknown", "control_authority": "none",
                "arithmetic": {"decimal_precision": 70, "relative_round_support": "1e-60", "physical_uncertainty_model": None},
                "limits": ["Reversible pressure cancellation is a state-function identity, not an empirical pressure benefit.",
                    "Work efficiencies are authored isothermal-work sensitivities, not measured or isentropic compressor/expander performance.",
                    "Work-equivalent coupling is ideal; no actual fuel-cell DC output, stack efficiency, kinetics, rating, heating, realair, fugacity, phase stability, tank or installed system is inferred.",
                    "Temperature cases have different external thermal reference states; they do not establish an operating-temperature or environmental-exergy benefit.",
                    "Signed heat/work is retained. Source central-fit values and numerical precision are not measurement uncertainty; hashes do not authenticate provenance."]}
            result["calculation_sha256"] = digest(result)
            return result
        except (KeyError, TypeError, ZeroDivisionError, OverflowError) as exc:
            raise ValueError("malformed or unsupported producer reference packet") from exc
