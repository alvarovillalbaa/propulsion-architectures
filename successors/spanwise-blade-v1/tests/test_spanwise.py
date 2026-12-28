"""Independent beam identities, equilibrium, section limits and source refusal."""

from copy import deepcopy
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction
import json
import importlib.machinery
import math
from pathlib import Path
import unittest
from unittest.mock import patch

import spanwise_blade
from spanwise_blade import evaluate, digest
from fixtures import cases, example, subdivide


class SpanwiseTests(unittest.TestCase):
    def test_uniform_reduces_to_frozen_prismatic_v1_equations(self):
        record = example()
        result = evaluate(record)
        root = Path(__file__).resolve().parents[3]
        old = json.loads((root/"successors/propeller-material-v1/examples/screen.json").read_text())
        old["geometry"].update(radius_m=.5, root_radius_m=.05, blade_count=2, chord_m=.04, thickness_m=.006)
        old["operation"].update(thrust_N=100., rpm=1500.)
        old["material"].update(density_kg_m3=2700., youngs_modulus_Pa=7e10)
        previous = spanwise_blade._bound_module("successors/propeller-material-v1/src/propeller_materials.py", "_test_uniform_v1").screen(old)
        blade = previous["nominal_blade"]
        for current, expected in ((result["unprestressed_tip_deflection_m"], blade["unprestressed_tip_deflection_m"]),
                (result["root_bending_moment_N_m"], blade["root_moment_N_m"]),
                (result["all_blades_mass_kg"], previous["blade_mass_kg"]),
                (result["segments"][0]["inner_section"]["centrifugal_normal_stress_Pa"], blade["centrifugal_root_stress_Pa"])):
            self.assertAlmostEqual(current/expected, 1., places=12)

    def test_equal_total_triangular_load_has_independent_exact_ratios(self):
        uniform = evaluate(cases()["uniform"])
        triangular = evaluate(cases()["outward_triangular"])
        self.assertAlmostEqual(triangular["root_transverse_force_N"], uniform["root_transverse_force_N"], places=12)
        self.assertAlmostEqual(triangular["root_bending_moment_N_m"]/uniform["root_bending_moment_N_m"], float(Fraction(4, 3)), places=12)
        self.assertAlmostEqual(triangular["unprestressed_tip_deflection_m"]/uniform["unprestressed_tip_deflection_m"], float(Fraction(22, 15)), places=12)
        with localcontext() as context:
            context.prec = 50
            D = Decimal
            L, force, E, b, h = map(D, (".45", "50", "70000000000", ".04", ".006"))
            exact = D(11)*force*L**3/(D(60)*E*(b*h**3/D(12)))
            self.assertLess(abs(D(str(triangular["unprestressed_tip_deflection_m"]))-exact)/exact, D("1e-13"))

    def test_thin_outer_half_can_be_more_stressed_than_root(self):
        record = cases()["thin_outer_half"]
        record["rpm"] = 0.
        result = evaluate(record)
        inner = result["segments"][0]["inner_section"]
        weak = result["segments"][1]["inner_section"]
        self.assertAlmostEqual(weak["surface_bending_stress_Pa"]/inner["surface_bending_stress_Pa"], 4., places=12)
        self.assertEqual(result["maximum_stress_candidates"][0]["segment_index"], 1)

    def test_interface_keeps_both_stress_limits_and_continuous_resultants(self):
        result = evaluate(cases()["thin_outer_half"])
        interface = result["interfaces"][1]
        left, right = interface["inboard_section_limit"], interface["outboard_section_limit"]
        for key in ("axial_force_N", "transverse_shear_N", "bending_moment_N_m"):
            self.assertEqual(left[key], right[key])
        self.assertNotEqual(left["area_m2"], right["area_m2"])
        self.assertNotEqual(left["surface_bending_stress_Pa"], right["surface_bending_stress_Pa"])
        self.assertEqual(result["segments"][0]["outer_deflection_m"], result["segments"][1]["inner_deflection_m"])
        self.assertEqual(result["segments"][0]["outer_slope_rad"], result["segments"][1]["inner_slope_rad"])

    def test_mass_centroid_and_inertial_moments_have_independent_decimal_balance(self):
        record = cases()["thin_outer_half"]
        record["equivalent_transverse_acceleration_m_s2"] = 25.
        for segment in record["segments"]:
            segment.update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=0.)
        result = evaluate(record)
        with localcontext() as context:
            context.prec = 50
            D = lambda value: Decimal(str(value))
            mass = moment = Decimal(0)
            for segment in record["segments"]:
                m = D(2700)*D(segment["chord_m"])*D(segment["thickness_m"])*(D(segment["r_outer_m"])-D(segment["r_inner_m"]))
                mass += m
                moment += m*(D(segment["r_inner_m"])+D(segment["r_outer_m"]))/2
            self.assertAlmostEqual(result["one_blade_mass_kg"]/float(mass), 1., places=13)
            self.assertAlmostEqual(result["radial_mass_centroid_m"]/float(moment/mass), 1., places=13)
        self.assertAlmostEqual(result["root_transverse_force_N"], 25*result["one_blade_mass_kg"], places=12)
        self.assertAlmostEqual(result["root_bending_moment_N_m"], 25*result["one_blade_mass_kg"]*(result["radial_mass_centroid_m"]-result["root_radius_m"]), places=12)
        self.assertAlmostEqual(result["root_centrifugal_force_N"]/(result["angular_speed_rad_s"]**2*result["one_blade_mass_kg"]*result["radial_mass_centroid_m"]), 1., places=13)

    def test_piecewise_stiffness_has_closed_form_compliance(self):
        uniform = evaluate(cases()["uniform"])
        weak = evaluate(cases()["thin_outer_half"])
        # Under uniform q, the inner half contributes15/128 and outer1/128
        # of q L4/EI. Quarter thickness makes outer I smaller by64.
        self.assertAlmostEqual(weak["unprestressed_tip_deflection_m"]/uniform["unprestressed_tip_deflection_m"], float(Fraction(79, 16)), places=12)

    def test_subdivision_does_not_change_the_physical_model(self):
        for name in ("uniform", "outward_triangular", "thin_outer_half", "nasa_inertial_only"):
            original = cases()[name]
            reference = evaluate(original)
            for count in (2, 8, 16):
                changed = evaluate(subdivide(original, count))
                for key in ("one_blade_mass_kg", "root_transverse_force_N", "root_bending_moment_N_m", "root_centrifugal_force_N", "unprestressed_tip_deflection_m", "tip_slope_rad", "maximum_nominal_von_mises_Pa"):
                    self.assertAlmostEqual(changed[key]/reference[key], 1., places=12)

    def test_independent_trapezoid_equilibrium_and_curvature_refine_to_solution(self):
        record = cases()["thin_outer_half"]
        record["equivalent_transverse_acceleration_m_s2"] = 20.
        record["segments"][0].update(aerodynamic_load_inner_N_m=20., aerodynamic_load_outer_N_m=80.)
        record["segments"][1].update(aerodynamic_load_inner_N_m=80., aerodynamic_load_outer_N_m=140.)
        exact = evaluate(record)
        errors = []
        # Independently integrate q->V->M from the tip, then M/EI->slope->y
        # from the root by repeated trapezoids. No production polynomial formulas.
        for count in (16, 32, 64):
            cells = []
            for segment in record["segments"]:
                dx = (segment["r_outer_m"]-segment["r_inner_m"])/count
                area = segment["chord_m"]*segment["thickness_m"]
                EI = 7e10*segment["chord_m"]*segment["thickness_m"]**3/12
                body = 2700*area*20
                a, b = segment["aerodynamic_load_inner_N_m"], segment["aerodynamic_load_outer_N_m"]
                for i in range(count):
                    cells.append((dx, a+(b-a)*i/count+body, a+(b-a)*(i+1)/count+body, EI))
            force = moment = 0.
            values = []
            for dx, q0, q1, EI in reversed(cells):
                outer_force, outer_moment = force, moment
                force += (q0+q1)*dx/2
                moment += (force+outer_force)*dx/2
                values.append((dx, moment/EI, outer_moment/EI))
            slope = displacement = 0.
            for dx, inner_curvature, outer_curvature in reversed(values):
                previous = slope
                slope += (inner_curvature+outer_curvature)*dx/2
                displacement += (previous+slope)*dx/2
            self.assertAlmostEqual(force, exact["root_transverse_force_N"], places=11)
            errors.append([abs(moment/exact["root_bending_moment_N_m"]-1),
                           abs(slope/exact["tip_slope_rad"]-1),
                           abs(displacement/exact["unprestressed_tip_deflection_m"]-1)])
        for i in range(3):
            self.assertGreater(errors[0][i], 0)
            self.assertLess(errors[-1][i], errors[0][i]/12)
            self.assertLess(errors[-1][i], .0002)

    def test_reciprocal_work_and_deflection_profile_match_independent_polynomials(self):
        record = example()
        record["rpm"] = 0.
        record["materials"][0].update(density_kg_m3=1., youngs_modulus_Pa=12.)
        record["segments"][0].update(r_inner_m=0., r_outer_m=1., chord_m=1., thickness_m=1.,
                                      aerodynamic_load_inner_N_m=1., aerodynamic_load_outer_N_m=1.)
        first = evaluate(subdivide(record, 6))
        record["segments"][0].update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=2.)
        second = evaluate(subdivide(record, 6))
        weights = [Fraction(v, 840) for v in (41, 216, 27, 272, 27, 216, 41)]
        work12 = work21 = 0.
        for index, (point1, point2, weight) in enumerate(zip(first["interfaces"], second["interfaces"], weights)):
            x = Fraction(index, 6)
            y1 = x**2/4-x**3/6+x**4/24
            y2 = x**2/3-x**3/6+x**5/60
            self.assertAlmostEqual(point1["deflection_m"], float(y1), places=13)
            self.assertAlmostEqual(point2["deflection_m"], float(y2), places=13)
            work12 += float(weight)*point2["deflection_m"]
            work21 += float(weight)*float(2*x)*point1["deflection_m"]
        self.assertAlmostEqual(work12, float(Fraction(13, 180)), places=13)
        self.assertAlmostEqual(work21, work12, places=13)

    def test_all_resultants_close_and_tip_is_free(self):
        for record in cases().values():
            result = evaluate(record)
            self.assertLess(abs(result["force_balance_residual_N"]), 1e-10)
            self.assertLess(abs(result["moment_balance_residual_N_m"]), 1e-10)
            tip = result["interfaces"][-1]["inboard_section_limit"]
            for key in ("axial_force_N", "transverse_shear_N", "bending_moment_N_m"):
                self.assertEqual(tip[key], 0.)

    def test_section_von_mises_matches_independent_dense_thickness_grid(self):
        result = evaluate(cases()["thin_outer_half"])
        for interface in result["interfaces"]:
            for side in ("inboard_section_limit", "outboard_section_limit"):
                section = interface[side]
                if section is None:
                    continue
                a, b, c = (section[key] for key in ("centrifugal_normal_stress_Pa", "surface_bending_stress_Pa", "maximum_transverse_shear_stress_Pa"))
                grid = max(math.hypot(a+b*z/2000, math.sqrt(3)*c*(1-(z/2000)**2)) for z in range(-2000, 2001))
                self.assertGreaterEqual(section["maximum_nominal_von_mises_Pa"]+1e-8, grid)
                self.assertLessEqual(section["maximum_nominal_von_mises_Pa"]-grid, max(1e-8, grid*1e-6))

    def test_partial_nasa_properties_are_resolved_not_caller_substituted(self):
        result = evaluate(cases()["nasa_uniform"])
        material = result["materials"][0]
        self.assertEqual(material["evidence_class"], "sourced_report_parameterization")
        self.assertIsNone(material["reference"]["partial_material_card"]["yield_strength_Pa"])
        self.assertIsNone(material["qualified_allowable_stress_Pa"])
        self.assertIsNone(result["qualified_allowable_stress_Pa"])
        self.assertEqual(result["strength_assessment"], "not_available")
        bad = cases()["nasa_uniform"]
        bad["materials"][0]["youngs_modulus_Pa"] = 1e20
        with self.assertRaises(ValueError):
            evaluate(bad)

    def test_reference_consumer_pins_decimal_context_without_mutating_caller(self):
        record = cases()["nasa_uniform"]
        expected = evaluate(record)
        with localcontext() as context:
            context.prec = 1
            context.rounding = "ROUND_DOWN"
            context.Emin, context.Emax = -1, 1
            context.traps[Inexact] = True
            result = evaluate(record)
            self.assertEqual(result, expected)
            self.assertEqual(context.prec, 1)
            self.assertEqual(context.rounding, "ROUND_DOWN")
            self.assertEqual(context.Emax, 1)
            self.assertTrue(context.traps[Inexact])

    def test_unsupported_temperature_geometry_and_signed_load_refuse(self):
        mutations = [lambda r: r.update(material_temperature_K=400.),
                     lambda r: r["segments"][0].update(aerodynamic_load_outer_N_m=-1.),
                     lambda r: r["segments"][0].update(r_inner_m=-.1),
                     lambda r: r["segments"][0].update(r_outer_m=.05),
                     lambda r: r["materials"][0].update(youngs_modulus_Pa=0.)]
        for mutate in mutations:
            record = example()
            mutate(record)
            with self.assertRaises(ValueError):
                evaluate(record)
        nasa = cases()["nasa_uniform"]
        nasa["material_temperature_K"] = 400.
        with self.assertRaises(ValueError):
            evaluate(nasa)
        gap = subdivide(example(), 2)
        gap["segments"][1]["r_inner_m"] += 1e-5
        with self.assertRaises(ValueError):
            evaluate(gap)

    def test_nonfinite_boolean_oversized_integer_and_unresolved_identity_refuse(self):
        for value in (True, math.nan, math.inf, 10**10000):
            record = example()
            record["rpm"] = value
            with self.assertRaises(ValueError):
                evaluate(record)
        for record in (dict(example(), blade_count=True), dict(example(), materials=[])):
            with self.assertRaises(ValueError):
                evaluate(record)
        record = example()
        record["segments"][0]["material_id"] = "unresolved"
        with self.assertRaises(ValueError):
            evaluate(record)

    def test_domain_checks_do_not_establish_strength_or_rotor_feasibility(self):
        for name, reason in (("outside_slenderness", "global_beam_slenderness"),
                             ("outside_small_deformation", "small_slope")):
            result = evaluate(cases()[name])
            self.assertEqual(result["status"], "outside_declared_1D_domain")
            self.assertIn(reason, result["domain_reasons"])
            self.assertEqual(result["physical_feasibility"], "not_established")
            self.assertEqual(result["flight_authority"], "none")
            self.assertIsNone(result["full_rotor_assembly_mass_kg"])
        centrifugal_only = example()
        centrifugal_only["rpm"] = 100000.
        centrifugal_only["segments"][0].update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=0.)
        result = evaluate(centrifugal_only)
        self.assertEqual(result["unprestressed_tip_deflection_m"], 0.)
        self.assertIn("small_normal_strain", result["domain_reasons"])
        self.assertEqual(result["status"], "outside_declared_1D_domain")

    def test_zero_load_and_zero_speed_do_not_imply_unique_hotspot(self):
        record = example()
        record["rpm"] = 0.
        for segment in record["segments"]:
            segment.update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=0.)
        result = evaluate(subdivide(record, 2))
        self.assertEqual(result["unprestressed_tip_deflection_m"], 0.)
        self.assertEqual(result["maximum_nominal_von_mises_Pa"], 0.)
        self.assertIn("entire span", result["maximum_location_scope"])

    def test_input_and_exact_consumer_producer_sources_are_bound(self):
        record = example()
        saved = deepcopy(record)
        result = evaluate(record)
        self.assertEqual(record, saved)
        self.assertEqual(result["input_sha256"], digest(record))
        self.assertIn("successors/nasa6061-reference-v1/parameters.json", result["source_sha256"])
        with patch.object(importlib.machinery.SourceFileLoader, "exec_module", side_effect=AssertionError("cached producer bytecode path used")):
            self.assertEqual(evaluate(saved), result)
        record["rpm"] += 1
        self.assertNotEqual(evaluate(record)["calculation_sha256"], result["calculation_sha256"])
        with patch.dict(spanwise_blade.PINS, {"successors/nasa6061-reference-v1/parameters.json": "0"*64}):
            with self.assertRaisesRegex(ValueError, "source changed"):
                evaluate(saved)


if __name__ == "__main__":
    unittest.main()
