"""T2: analytic mechanics and ideal-flow identities, no measured material claims."""

from copy import deepcopy
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import unittest

from propeller_materials import max_von_mises, screen


def fixture():
    return json.loads((Path(__file__).resolve().parents[1]/"examples/screen.json").read_text())


class MaterialScreenTests(unittest.TestCase):
    def test_hover_decimal_power_and_complete_blade_mass(self):
        record = fixture()
        result = screen(record)
        with localcontext() as ctx:
            ctx.prec = 45
            D = Decimal
            area = D(str(math.pi))*D("0.5")**2
            velocity = (D(100)/(2*D("1.225")*area)).sqrt()
        self.assertAlmostEqual(result["ideal_disk"]["induced_speed_m_s"], float(velocity))
        self.assertAlmostEqual(result["ideal_disk"]["ideal_power_lower_bound_W"], 100*float(velocity))
        self.assertAlmostEqual(result["blade_mass_kg"], .3456)
        self.assertIsNone(result["full_rotor_assembly_mass_kg"])
        self.assertEqual(result["status"], "passes_declared_screen")
        self.assertEqual(result["physical_feasibility"], "not_established")

    def test_forward_flow_momentum_identity_and_small_thrust_root(self):
        for thrust, forward in ((100., 20.), (1e-9, 100.)):
            record = fixture()
            record["operation"]["thrust_N"] = thrust
            record["fluid"]["axial_speed_m_s"] = forward
            result = screen(record)
            disk = result["ideal_disk"]
            induced = disk["induced_speed_m_s"]
            self.assertGreater(induced, 0)
            reconstructed = 2*1.225*math.pi*.5**2*induced*(forward+induced)
            self.assertAlmostEqual(reconstructed/thrust, 1., places=13)
            self.assertAlmostEqual(disk["propulsive_efficiency"], forward/(forward+induced))
            self.assertGreaterEqual(disk["ideal_power_lower_bound_W"], thrust*forward)

    def test_independent_uniform_beam_integrals(self):
        result = screen(fixture())
        beam = result["nominal_blade"]
        # Independently sum centrifugal mass elements; linear r integrand gives
        # exact midpoint quadrature, apart from floating-point rounding.
        dr, force = .45/1000, 0.
        omega = 100*math.pi
        for i in range(1000):
            radius = .05+(i+.5)*dr
            force += 1600*.04*.006*dr*omega**2*radius
        self.assertAlmostEqual(beam["centrifugal_root_stress_Pa"]/(force/(.04*.006)), 1., places=13)
        self.assertAlmostEqual(beam["root_moment_N_m"], 11.25)
        self.assertAlmostEqual(beam["root_shear_N"], 50.)
        self.assertAlmostEqual(beam["surface_bending_stress_Pa"], 46875000.)
        expected_deflection = (100/2/.45)*.45**4/(8*50e9*(.04*.006**3/12))
        self.assertAlmostEqual(beam["unprestressed_tip_deflection_m"], expected_deflection)

    def test_exact_stress_limits_and_interior_maximum(self):
        for stresses, expected in (((0., 0., 0.), 0.), ((10., 20., 0.), 30.),
                                   ((0., 0., 4.), 4*math.sqrt(3)), ((4., 0., 0.), 4.)):
            self.assertAlmostEqual(max_von_mises(*stresses)[0], expected)
        peak, position = max_von_mises(1., 1., 10.)
        self.assertTrue(0 < position < 1)
        self.assertGreater(peak, math.hypot(1, math.sqrt(3)*10))

    def test_stationary_solver_encloses_independent_full_section_grid(self):
        for a in (0., .2, 2., 10.):
            for b in (0., .2, 2., 10.):
                for c in (0., .2, 2., 10.):
                    peak, _ = max_von_mises(a, b, c)
                    dense = max(math.hypot(a+b*z, math.sqrt(3)*c*(1-z*z))
                                for z in (i/1000 for i in range(-1000, 1001)))
                    self.assertGreaterEqual(peak+1e-12, dense)
                    self.assertLess(peak-dense, 2e-5)

    def test_rotation_scaling_and_relative_tip_flow(self):
        record = fixture()
        record["operation"]["thrust_N"] = 0
        a = screen(record)
        record["operation"]["rpm"] *= 2
        b = screen(record)
        self.assertAlmostEqual(b["nominal_blade"]["centrifugal_root_stress_Pa"],
                               4*a["nominal_blade"]["centrifugal_root_stress_Pa"])
        record = fixture()
        record["fluid"]["axial_speed_m_s"] = 30
        result = screen(record)
        k = result["kinematics"]
        self.assertGreater(k["ideal_relative_tip_mach"], k["rotational_tip_speed_m_s"]/k["sound_speed_m_s"])

    def test_lower_bound_power_is_one_sided_and_domain_limits_are_separate(self):
        record = fixture()
        record["operation"]["available_shaft_power_W"] = 1
        result = screen(record)
        self.assertEqual(result["ideal_disk"]["power_assessment"], "insufficient_even_for_ideal_disk")
        self.assertEqual(result["status"], "fails_declared_screen")
        record = fixture()
        record["material"]["temperature_max_K"] = 280
        result = screen(record)
        self.assertEqual(result["status"], "outside_model_domain")
        self.assertIn("material_temperature", result["domain_reasons"])
        for geometry, reason in (({"chord_m": .2}, "beam_slenderness"),
                                 ({"thickness_m": .001}, "small_deflection")):
            record = fixture()
            record["geometry"].update(geometry)
            self.assertIn(reason, screen(record)["domain_reasons"])

    def test_zero_load_and_zero_rotation_are_finite(self):
        record = fixture()
        record["operation"].update(thrust_N=0, rpm=0, available_shaft_power_W=0)
        result = screen(record)
        self.assertEqual(result["ideal_disk"]["ideal_power_lower_bound_W"], 0)
        self.assertIsNone(result["ideal_disk"]["ideal_torque_lower_bound_N_m"])
        self.assertIsNone(result["ideal_disk"]["propulsive_efficiency"])
        self.assertEqual(result["nominal_blade"]["max_von_mises_Pa"], 0)
        json.dumps(result, allow_nan=False)

    def test_invalid_shapes_units_nonfinite_and_unsupported_materials(self):
        mutations = [lambda r: r.update(extra=True), lambda r: r["geometry"].update(radius_m=0),
                     lambda r: r["geometry"].update(radius_m=10**400),
                     lambda r: r["geometry"].update(blade_count=True),
                     lambda r: r["geometry"].update(root_radius_m=.5),
                     lambda r: r["units"].update(length="mm"),
                     lambda r: r["operation"].update(rpm=0),
                     lambda r: r["operation"].update(thrust_N=1e-320),
                     lambda r: r["material"].update(model="composite"),
                     lambda r: r["material"].update(youngs_modulus_Pa=float("nan")),
                     lambda r: r["fluid"].update(density_kg_m3=float("inf")),
                     lambda r: r["fluid"].update(gamma=1),
                     lambda r: r["criteria"].update(safety_factor=.9),
                     lambda r: r["criteria"].update(max_disk_axial_mach=.4),
                     lambda r: r["provenance"].update(material="")]
        for mutate in mutations:
            record = fixture()
            mutate(record)
            with self.subTest(record=record), self.assertRaises(ValueError):
                screen(record)

    def test_input_unchanged_and_every_criterion_binds_the_record(self):
        record = fixture()
        original = deepcopy(record)
        a = screen(record)
        self.assertEqual(record, original)
        record["criteria"]["safety_factor"] = 3
        b = screen(record)
        self.assertNotEqual(a["input_sha256"], b["input_sha256"])
        self.assertNotEqual(a["calculation_sha256"], b["calculation_sha256"])
        self.assertAlmostEqual(b["nominal_blade"]["allowable_static_stress_Pa"], 1e8)


if __name__ == "__main__":
    unittest.main()
