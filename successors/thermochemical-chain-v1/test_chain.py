"""Independent reference-state energy, entropy and open-system mass checks."""

from copy import deepcopy
from decimal import Inexact, ROUND_UP, localcontext
from fractions import Fraction as F
from pathlib import Path
import unittest
from unittest.mock import patch

from thermochemical_chain import VERSION, KEYS, digest, evaluate, reaction, read

PRODUCER = Path(__file__).resolve().parent / "inputs/en02-standard-thermodynamics-v1"


def artifacts():
    # Explicit file exchange; never import the producer or its equations.
    return {key: read(PRODUCER / (key + ".json")) for key in sorted(KEYS)}


def example(payloads, **changes):
    value = {"schema_version": VERSION, "case_id": "one-mol-water-reference",
             "conditions": {"temperature_K": "298.15", "standard_pressure_Pa": "100000", "activities": "unity",
                            "feed_state": "standard_gases", "heat_sink_temperature_K": "298.15"},
             "water_product_phase": "liquid", "oxygen_supply": "external", "product_retained_fraction": "0",
             "efficiency": {"basis": "LHV", "value": "0.5"}, "drive_efficiency": "1",
             "segments": [{"segment_id": "constant", "duration_s": "1", "shaft_power_W": ["120913", "120913"],
                           "auxiliary_power_W": ["0", "0"]}],
             "producer_payload_sha256": {k: digest(v) for k, v in payloads.items()}}
    value.update(changes)
    return value


class ThermochemicalChainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payloads = artifacts()

    def test_one_mol_analytic_energy_and_external_mass(self):
        result = evaluate(example(self.payloads), self.payloads)
        self.assertEqual(F(result["energy"]["shaft_J"]), 120913)
        self.assertEqual(F(result["energy"]["reaction_enthalpy_release_J"]), 285830)
        self.assertEqual(F(result["energy"]["cell_rejected_heat_J"]), 164917)
        self.assertEqual(F(result["mass"]["reacted_hydrogen_kg"]), F(".00201588"))
        self.assertEqual(F(result["mass"]["consumed_oxygen_kg"]), F(".01599940"))
        self.assertEqual(F(result["mass"]["all_consumed_reactants_kg"]), F(".01801528"))
        self.assertEqual(result["mass_trajectory"][0]["mass_residual_kg"], "0")

    def test_equal_physical_HHV_and_LHV_efficiencies_are_exactly_equivalent(self):
        a = example(self.payloads)
        b = example(self.payloads, efficiency={"basis": "HHV", "value": {"numerator": "120913", "denominator": "285830"}})
        left, right = evaluate(a, self.payloads), evaluate(b, self.payloads)
        for field in ("energy", "mass", "electrical_segments", "mass_trajectory"):
            self.assertEqual(left[field], right[field])
        for field in ("effective_HHV_efficiency", "effective_LHV_efficiency"):
            self.assertEqual(left["efficiency_limits"][field], right["efficiency_limits"][field])
        self.assertNotEqual(left["efficiency_limits"]["maximum_for_declared_basis"],
                            right["efficiency_limits"]["maximum_for_declared_basis"])

    def test_gas_liquid_product_heat_difference_is_44004J_per_mol(self):
        liquid = evaluate(example(self.payloads), self.payloads)
        gas = evaluate(example(self.payloads, water_product_phase="ideal_gas"), self.payloads)
        self.assertEqual(liquid["mass"], gas["mass"])
        self.assertEqual(F(liquid["energy"]["total_rejected_heat_J"]) - F(gas["energy"]["total_rejected_heat_J"]), 44004)
        self.assertNotEqual(liquid["energy"]["maximum_electrical_work_J"], gas["energy"]["maximum_electrical_work_J"])

    def test_external_oxidizer_retained_product_grows_onboard_mass(self):
        result = evaluate(example(self.payloads, product_retained_fraction="1"), self.payloads)
        self.assertEqual(F(result["mass"]["initial_onboard_reactive_inventory_kg"]), F(".00201588"))
        self.assertEqual(F(result["mass"]["final_onboard_reactive_inventory_kg"]), F(".01801528"))
        self.assertEqual(result["mass"]["peak_onboard_reactive_inventory_kg"], result["mass"]["final_onboard_reactive_inventory_kg"])
        self.assertEqual(F(result["mass_trajectory"][0]["external_oxygen_uptake_kg"]), F(".0159994"))

    def test_onboard_reactants_fully_retained_product_conserves_inventory(self):
        result = evaluate(example(self.payloads, oxygen_supply="onboard", product_retained_fraction="1"), self.payloads)
        mass = result["mass"]
        self.assertEqual(mass["initial_onboard_reactive_inventory_kg"], mass["final_onboard_reactive_inventory_kg"])
        self.assertEqual(result["mass_trajectory"][0]["external_oxygen_uptake_kg"], "0")

    def test_piecewise_linear_power_integral_and_subdivision_invariance(self):
        case = example(self.payloads, drive_efficiency=".8", product_retained_fraction=".25")
        case["segments"] = [{"segment_id": "ramp", "duration_s": "4", "shaft_power_W": ["10", "30"], "auxiliary_power_W": ["1", "5"]}]
        result = evaluate(case, self.payloads)
        self.assertEqual(F(result["energy"]["shaft_J"]), 80)
        self.assertEqual(F(result["energy"]["dc_J"]), 112)
        self.assertEqual(F(result["energy"]["drive_rejected_heat_J"]), 20)
        case["segments"] = [{"segment_id": "left", "duration_s": "2", "shaft_power_W": ["10", "20"], "auxiliary_power_W": ["1", "3"]},
                            {"segment_id": "right", "duration_s": "2", "shaft_power_W": ["20", "30"], "auxiliary_power_W": ["3", "5"]}]
        split = evaluate(case, self.payloads)
        self.assertEqual(result["energy"], split["energy"])
        self.assertEqual(result["mass"], split["mass"])

    def test_entropy_balance_and_exergy_destruction_with_drive_aux(self):
        case = example(self.payloads, drive_efficiency=".9")
        case["segments"][0]["auxiliary_power_W"] = ["10", "30"]
        r = evaluate(case, self.payloads)
        q = F(r["energy"]["total_rejected_heat_J"])
        shaft = F(r["energy"]["shaft_J"])
        h = F(r["energy"]["reaction_enthalpy_release_J"])
        self.assertLess(abs(h - shaft - q), F(1, 10 ** 60))
        self.assertLess(abs(F(r["energy"]["exergy_destroyed_J"]) - F("298.15") * F(r["energy"]["entropy_generated_J_K"])), F(1, 10 ** 60))
        self.assertGreater(F(r["energy"]["entropy_generated_J_K"]), 0)

    def test_phase_specific_second_law_limit_is_enforced(self):
        for phase in ("liquid", "ideal_gas"):
            with self.subTest(phase=phase), self.assertRaisesRegex(ValueError, "Gibbs-work"):
                evaluate(example(self.payloads, water_product_phase=phase, efficiency={"basis": "LHV", "value": "1"}), self.payloads)
        p = self.payloads["liquid-oxygen-onboard"]
        w = F(p["thermodynamics"]["reversible_electrical_work_J_mol_water"])
        exact_eta = w / F(241826)
        case = example(self.payloads, efficiency={"basis": "LHV", "value": {"numerator": str(exact_eta.numerator), "denominator": str(exact_eta.denominator)}})
        self.assertEqual(F(evaluate(case, self.payloads)["energy"]["entropy_generated_J_K"]), 0)

    def test_payload_tampering_even_rehashed_is_independently_rejected(self):
        mutations = [lambda p: p["liquid-oxygen-onboard"]["thermodynamics"].update(reaction_gibbs_J_mol_water="-1"),
                     lambda p: p["liquid-oxygen-external"]["species_ledger"][0].update(mass_g="4"),
                     lambda p: p["liquid-oxygen-external"]["species_ledger"][1].update(supply="onboard"),
                     lambda p: p["liquid-oxygen-onboard"]["conditions"].update(temperature_K="300"),
                     lambda p: p["ideal_gas-oxygen-external"]["reaction_basis"].update(electron_mol="4")]
        for mutation in mutations:
            changed = deepcopy(self.payloads); mutation(changed)
            for key in KEYS:
                if changed[key] != self.payloads[key]:
                    with self.subTest(reaction=key), self.assertRaises(ValueError):
                        reaction(changed[key], key)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                evaluate(example(changed), changed)
        case = example(self.payloads); case["producer_payload_sha256"][sorted(KEYS)[0]] = "0" * 64
        with self.assertRaisesRegex(ValueError, "payload changed"):
            evaluate(case, self.payloads)

    def test_case_cannot_redeclare_source_dataset_or_binding_manifest(self):
        changed = deepcopy(self.payloads)
        for payload in changed.values():
            payload["dataset"]["mass_convention"] = "another mass convention under the old identity"
        with self.assertRaisesRegex(ValueError, "pinned producer"):
            evaluate(example(changed), changed)
        with patch("thermochemical_chain.INPUT_BINDING_SHA256", "0" * 64), self.assertRaisesRegex(ValueError, "immutable producer binding"):
            evaluate(example(self.payloads), self.payloads)

    def test_invalid_case_domains_fail_without_repair(self):
        for changes in ({"drive_efficiency": "0"}, {"product_retained_fraction": "1.1"},
                        {"oxygen_supply": "actual_air"}, {"efficiency": {"basis": "unknown", "value": ".5"}},
                        {"segments": []}, {"unknown": "field"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                evaluate(example(self.payloads, **changes), self.payloads)
        for value in ("NaN", "1e300", "1e999999999999999999999999999999", 1.0, True, "-1"):
            case = example(self.payloads); case["segments"][0]["shaft_power_W"][0] = value
            with self.subTest(value=value), self.assertRaises(ValueError): evaluate(case, self.payloads)

    def test_zero_demand_is_zero_reaction_not_an_installation_claim(self):
        case = example(self.payloads); case["segments"][0]["shaft_power_W"] = ["0", "0"]
        result = evaluate(case, self.payloads)
        self.assertEqual(set(result["energy"].values()), {"0"})
        self.assertEqual(set(result["mass"].values()), {"0"})
        self.assertFalse(result["physical_validation"])
        self.assertEqual(result["global_aircraft_feasibility"], "unknown")

    def test_private_format_context_and_no_input_mutation(self):
        case = example(self.payloads); original = deepcopy((case, self.payloads))
        expected = evaluate(case, self.payloads)
        with localcontext() as c:
            c.prec = 2; c.rounding = ROUND_UP; c.Emax = 2; c.Emin = -2; c.traps[Inexact] = True
            self.assertEqual(evaluate(case, self.payloads), expected)
        self.assertEqual((case, self.payloads), original)
        with patch("thermochemical_chain.IMPLEMENTATION_SHA256", "0" * 64), self.assertRaises(ValueError):
            evaluate(case, self.payloads)


if __name__ == "__main__":
    unittest.main()
