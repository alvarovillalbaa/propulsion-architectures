"""Independent conversions, authored interpolation and denied strength promotion."""

from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest

from nasa6061_reference import evaluate

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


class ReferenceTests(unittest.TestCase):
    def test_report_knots_with_independent_decimal_conversion(self):
        with localcontext() as ctx:
            ctx.prec = 40
            D = Decimal
            for F, rho, E in (("0", ".098", "10.18"), ("100", ".097", "9.94")):
                temperature = float((D(F)-32)*5/9+D("273.15"))
                result = evaluate(temperature)
                card = result["partial_material_card"]
                density = D(rho)*D("0.45359237")/D("0.0254")**3
                # Exact lbf in N, independently formed rather than importing
                # the adapter's pressure-conversion implementation.
                modulus = D(E)*1_000_000*D("4.4482216152605")/D("0.00064516")
                self.assertAlmostEqual(card["density_kg_m3"]/float(density), 1., places=14)
                self.assertAlmostEqual(card["youngs_modulus_Pa"]/float(modulus), 1., places=14)
                self.assertEqual(result["temperature_F"], float(F))

    def test_midpoint_is_authored_linear_interpolation(self):
        middle = evaluate(283.15)  # 50 degF exactly.
        low = evaluate(middle["partial_material_card"]["temperature_min_K"])
        high = evaluate(middle["partial_material_card"]["temperature_max_K"])
        for name in ("density_kg_m3", "youngs_modulus_Pa"):
            expected = (low["partial_material_card"][name]+high["partial_material_card"][name])/2
            self.assertAlmostEqual(middle["partial_material_card"][name]/expected, 1., places=14)
        self.assertAlmostEqual(middle["temperature_F"], 50.)
        self.assertIn("authored_linear", middle["interpolation"]["method"])
        self.assertIsNone(middle["interpolation_prediction_uncertainty"])

    def test_extrapolation_nonfinite_boolean_and_oversized_integer_rejected(self):
        card = evaluate(283.15)["partial_material_card"]
        for value in (card["temperature_min_K"]-1e-8, card["temperature_max_K"]+1e-8,
                      math.nan, math.inf, -math.inf, True, "283.15", None, 10**400):
            with self.subTest(value=value), self.assertRaises(ValueError):
                evaluate(value)

    def test_reported_yield_is_never_a_qualified_allowable(self):
        result = evaluate(283.15)
        self.assertGreater(result["reported_reference_yield_Pa"], 0.)
        self.assertIsNone(result["partial_material_card"]["yield_strength_Pa"])
        self.assertIsNone(result["qualified_allowable_stress_Pa"])
        self.assertIsNone(result["complete_propeller_material_card"])
        self.assertFalse(result["ready_for_full_propeller_screen"])
        self.assertEqual(result["strength_assessment"], "not_available")
        self.assertEqual(result["new_measurements"], 0)

    def test_actual_full_propeller_consumer_rejects_partial_card(self):
        sys.path.insert(0, str(ROOT/"successors/propeller-material-v1/src"))
        from propeller_materials import screen
        record = json.loads((ROOT/"successors/propeller-material-v1/examples/screen.json").read_text())
        record["material"] = evaluate(record["fluid"]["temperature_K"])["partial_material_card"]
        with self.assertRaises(ValueError):
            screen(record)

    def test_binding_and_returned_metadata_are_not_mutable_model_state(self):
        a = evaluate(283.15)
        original = deepcopy(a)
        a["identity"]["alloy"] = "changed"
        a["interpolation"]["domain_F"][0] = -100
        a["limitations"].clear()
        self.assertEqual(evaluate(283.15), original)
        other = evaluate(288.15)
        self.assertNotEqual(other["input_sha256"], original["input_sha256"])
        self.assertNotEqual(other["calculation_sha256"], original["calculation_sha256"])
        self.assertEqual(other["parameter_file_sha256"], original["parameter_file_sha256"])
        self.assertEqual(original["parameter_file_sha256"], hashlib.sha256((HERE/"parameters.json").read_bytes()).hexdigest())

    def test_identity_and_known_unknowns_follow_transcribed_source(self):
        result = evaluate(288.15)
        self.assertEqual(result["identity"]["alloy"], "6061")
        self.assertEqual(result["identity"]["temper"], "T6")
        self.assertEqual(result["identity"]["product_form"], "not_specified_for_property_table")
        self.assertIsNone(result["measurement_uncertainty"])
        self.assertEqual(result["source"]["property_locator"], "Table 1; printed page 14; PDF page 19 (one-based)")
        self.assertEqual(result["flight_authority"], "none")


if __name__ == "__main__":
    unittest.main()
