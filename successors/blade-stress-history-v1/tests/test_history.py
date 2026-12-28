from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import tempfile
import unittest

import authored
import blade_stress_history as model


class HistoryTests(unittest.TestCase):
    def test_fixed_signed_uniform_section_independent_decimal(self):
        # Direct uniform outboard equilibrium, independently integrated about
        # the selected midspan section, using a longer pi than binary64 math.pi.
        for z in (-1, 1):
            request = authored.request(scales=(0., .2, .1, 1., 0.), times=(0., 10., 20., 30., 40.), surface=z)
            result = model.produce(request)
            self.assertTrue(result["eligible_for_cycle_counting"])
            self.assertEqual(result["base_beam"], request["base_beam"])
            self.assertEqual(result["provenance"], request["provenance"])
            with localcontext() as context:
                context.prec = 60
                d = lambda value: Decimal(str(value))
                pi = Decimal("3.141592653589793238462643383279502884197169399375105820974944")
                rho = d(result["material_reference"]["density_kg_m3"])
                area, inertia = d(.04)*d(.006), d(.04)*d(.006)**3/12
                axial = rho*(d(1500)*2*pi/60)**2*(d(.5)**2-d(.275)**2)/2
                for row in result["samples"]:
                    moment = d(50/.45)*d(row["flap_load_scale"])*(d(.5)-d(.275))**2/2
                    stress = axial+z*moment*d(.006)/(2*inertia)
                    self.assertTrue(math.isclose(row["normal_stress_Pa"], float(stress), rel_tol=1e-12))
                    self.assertTrue(math.isclose(row["axial_force_N"], float(axial*area), rel_tol=1e-12))
            if z == -1:
                self.assertLess(min(r["normal_stress_Pa"] for r in result["samples"]), 0)
                self.assertGreater(max(r["normal_stress_Pa"] for r in result["samples"]), 0)

    def test_constant_rpm_and_load_give_constant_stress(self):
        result = model.produce(authored.request(scales=(.5, .5, .5)))
        self.assertEqual(len({r["normal_stress_Pa"] for r in result["samples"]}), 1)

    def test_both_step_limits_independent(self):
        request = authored.request(scales=(1., 1.), times=(0., 40.))
        outer = request["base_beam"]["segments"][1]
        outer["chord_m"], outer["thickness_m"] = .03, .004
        values = []
        for side in ("inboard_section_limit", "outboard_section_limit"):
            request["point"]["side"] = side
            result = model.produce(request)
            section = request["base_beam"]["segments"][side == "outboard_section_limit"]
            area, inertia = section["chord_m"]*section["thickness_m"], section["chord_m"]*section["thickness_m"]**3/12
            rho = result["material_reference"]["density_kg_m3"]
            normal = rho*outer["chord_m"]*outer["thickness_m"]*(1500*2*math.pi/60)**2*(.5**2-.275**2)/2
            moment = (50/.45)*(.5-.275)**2/2
            expected = normal/area-moment*section["thickness_m"]/(2*inertia)
            self.assertTrue(math.isclose(result["samples"][0]["normal_stress_Pa"], expected, rel_tol=1e-12))
            values.append(result["samples"][0]["normal_stress_Pa"])
        self.assertNotEqual(*values)

    def test_unsupported_domain_retains_all_knots(self):
        request = authored.request(scales=(0., 100., 0.))
        result = model.produce(request)
        self.assertEqual(result["status"], "refused_source_domain")
        self.assertFalse(result["eligible_for_cycle_counting"])
        self.assertEqual(result["evaluated_knots"], 3)
        self.assertEqual(result["failed_domain_knots"], [1])
        self.assertIsNone(result["physical_Miner_damage"])

    def test_unclosed_bad_time_and_nonnegative_load(self):
        for field, value in (("flap_load_scale", -.1), ("time_s", 0.), ("flap_load_scale", float("nan"))):
            request = authored.request()
            request["load_knots"][1][field] = value
            with self.assertRaises(ValueError):
                model.produce(request)
        request = authored.request()
        request["load_knots"][-1]["flap_load_scale"] = 1.
        with self.assertRaisesRegex(ValueError, "unclosed"):
            model.produce(request)

    def test_nonmaterial_side_and_moving_point_refused(self):
        for changes in ({"interface_index": 0, "side": "inboard_section_limit"},
                        {"surface_normalized_y": 0}, {"interface_index": True}, {"per_knot_points": []}):
            request = authored.request()
            request["point"].update(changes)
            with self.assertRaises(ValueError):
                model.produce(request)

    def test_measured_or_dynamic_declarations_refused(self):
        request = authored.request()
        request["provenance"]["evidence_class"] = "measured"
        with self.assertRaises(ValueError):
            model.produce(request)
        request = authored.request()
        request["assumptions"]["quasi_static"] = False
        with self.assertRaises(ValueError):
            model.produce(request)

    def test_reconstructable_request_hashes_and_no_strength(self):
        request = authored.request()
        result = model.produce(request)
        self.assertEqual(result["input_sha256"], model.digest(request))
        self.assertEqual(result["calculation_sha256"], model.digest({"version": model.VERSION, "input": request, "sources": result["source_sha256"]}))
        for key in ("qualified_fatigue_curve", "physical_Miner_damage", "remaining_life"):
            self.assertIsNone(result[key])
        for material in result["resolved_materials"]:
            self.assertIsNone(material["qualified_allowable_stress_Pa"])

    def test_exclusive_payload_and_raw_pin(self):
        result = model.produce(authored.request())
        with tempfile.TemporaryDirectory(prefix="blade-history-unit-") as directory:
            path = Path(directory)/"unit.json"
            pin = model.write_exclusive(path, result)
            self.assertEqual(pin["payload_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(pin["payload_bytes"], path.stat().st_size)
            self.assertEqual(json.loads(path.read_bytes()), result)
            with self.assertRaises(FileExistsError):
                model.write_exclusive(path, result)


if __name__ == "__main__":
    unittest.main()
