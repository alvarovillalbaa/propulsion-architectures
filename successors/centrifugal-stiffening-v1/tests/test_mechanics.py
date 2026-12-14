"""Authored numerical fixtures only; no registered six-case inputs are read."""

from copy import deepcopy
from decimal import Decimal, getcontext, localcontext
from pathlib import Path
import importlib.util
import unittest


PATH = Path(__file__).resolve().parents[1]/"mechanics.py"
SPEC = importlib.util.spec_from_file_location("centrifugal_mechanics_authored", PATH)
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)
D = Decimal


def authored():
    return {"schema": "ae03-centrifugal-stiffening-card/1.0.0", "geometry": {"root_radius_m": ".04", "span_m": ".3", "chord_m": ".03", "thickness_m": ".003"},
        "material": {"density_kg_m3": "2700", "youngs_modulus_Pa": "70000000000", "temperature_K": "290",
                     "provenance": "Authored isotropic sensitivity, not measured specimen properties", "qualified_allowable_Pa": None},
        "criteria": {"min_slenderness": "5", "max_slope_rad": ".1", "max_deflection_span_fraction": ".05", "max_normal_strain": ".01"}}, {
        "case_id": "authored-numerical-test", "load_shape": "uniform", "total_force_N": "1", "rpm": "0"}


class Mechanics(unittest.TestCase):
    def close(self, a, b, tolerance="1e-35"):
        with localcontext(M.CONTEXT):
            self.assertLessEqual(abs(D(a)-D(b)), D(tolerance)*max(D(1), abs(D(b))))

    def test_nonrotating_uniform_all_nodes(self):
        card, case = authored()
        with localcontext(M.CONTEXT):
            L = D(".3")
            ei = D("7e10")*D(".03")*D(".003")**3/12
            for mesh in (1, 8, 64):
                result = M.solve(card, case, mesh)
                for node in result["nodes"]:
                    t = D(node["normalized_span"])
                    expected = L**3/(24*ei)*t*t*(6-4*t+t*t)
                    slope = L**2/(6*ei)*t*(3-3*t+t*t)
                    self.close(node["deflection_m"], expected)
                    self.close(node["slope_rad"], slope)
                self.close(result["root_reaction_moment_N_m"], -L/2)
                self.assertEqual(D(result["geometric_energy_J"]), 0)

    def test_nonrotating_outward_triangle(self):
        card, case = authored()
        case["load_shape"] = "outward_triangular"
        with localcontext(M.CONTEXT):
            L = D(".3")
            ei = D("7e10")*D(".03")*D(".003")**3/12
            result = M.solve(card, case, 8)
            for node in result["nodes"]:
                x = L*D(node["normalized_span"])
                self.close(node["deflection_m"], (L*x*x/3-x**3/6+x**5/(60*L*L))/ei)
                self.close(node["slope_rad"], (2*L*x/3-x*x/2+x**4/(12*L*L))/ei)
            self.close(result["root_reaction_moment_N_m"], -2*L/3)
            uniform = M.solve(card, dict(case, load_shape="uniform"), 8)
            self.close(D(result["tip_deflection_m"])/D(uniform["tip_deflection_m"]), D(22)/15)

    def test_zero_load_has_zero_displacement_with_axial_prestress(self):
        card, case = authored()
        result = M.solve(card, dict(case, total_force_N="0", rpm="1700"), 8)
        self.assertEqual(D(result["tip_deflection_m"]), 0)
        self.assertEqual(D(result["load_work_J"]), 0)
        self.assertGreater(D(result["root_axial_force_N"]), 0)

    def test_centrifugal_force_and_material_mass(self):
        card, case = authored()
        result = M.solve(card, dict(case, rpm="900"), 8)
        with localcontext(M.CONTEXT):
            omega = D(900)*2*D(M.PI_TOKEN)/60
            mu = D(2700)*D(".03")*D(".003")
            self.close(result["blade_mass_kg"], mu*D(".3"))
            self.close(result["root_axial_force_N"], mu*omega*omega*(D(".34")**2-D(".04")**2)/2)
        self.assertEqual(D(result["element_fields"][-1]["axial_force_endpoints_N"][-1]), 0)

    def test_energy_balance_and_force_reaction(self):
        card, case = authored()
        result = M.solve(card, dict(case, rpm="1300"), 16)
        self.close(result["work_energy_residual_J"], 0)
        self.close(result["force_reaction_residual_N"], 0)
        self.close(result["moment_balance_residual_N_m"], 0)
        self.close(result["free_dof_residual_dimensionless"], 0)
        self.assertGreater(D(result["bending_energy_J"]), 0)
        self.assertGreater(D(result["geometric_energy_J"]), 0)

    def test_positive_prestress_decreases_ritz_compliance(self):
        card, case = authored()
        values = [M.solve(card, dict(case, rpm=rpm), 16) for rpm in ("0", "800", "1600")]
        self.assertGreater(D(values[0]["load_work_J"]), D(values[1]["load_work_J"]))
        self.assertGreater(D(values[1]["load_work_J"]), D(values[2]["load_work_J"]))

    def test_nested_ritz_spaces_increase_compliance(self):
        card, case = authored()
        values = [M.solve(card, dict(case, rpm="1400"), n) for n in (4, 8, 16)]
        self.assertLess(D(values[0]["load_work_J"]), D(values[1]["load_work_J"]))
        self.assertLess(D(values[1]["load_work_J"]), D(values[2]["load_work_J"]))

    def test_reciprocal_work_from_returned_displacement_fields(self):
        card, case = authored()
        case["rpm"] = "1400"
        uniform = M.solve(card, case, 8)
        triangular = M.solve(card, dict(case, load_shape="outward_triangular"), 8)
        with localcontext(M.CONTEXT):
            L, force = D(".3"), D(1)
            def cross_work(response, applied_shape):
                total = D(0)
                for left, right in zip(response["nodes"], response["nodes"][1:]):
                    x0 = L*D(left["normalized_span"])
                    length = L*(D(right["normalized_span"])-D(left["normalized_span"]))
                    w0, w1 = D(left["deflection_m"]), D(right["deflection_m"])
                    s0, s1 = D(left["slope_rad"]), D(right["slope_rad"])
                    # Reconstruct the physical cubic from four endpoint data;
                    # no primary shape, element matrix or force-vector helper.
                    coefficients = (w0, length*s0, 3*(w1-w0)-length*(2*s0+s1),
                                    2*(w0-w1)+length*(s0+s1))
                    values = []
                    for j in range(5):
                        xi = D(j)/4
                        displacement = D(0)
                        for coefficient in reversed(coefficients):
                            displacement = displacement*xi+coefficient
                        q = force/L if applied_shape == "uniform" else 2*force*(x0+length*xi)/(L*L)
                        values.append(q*displacement)
                    # Independent rational Boole quadrature is exact through
                    # degree5, exceeding both q*cubic field polynomial degrees.
                    total += length*sum((D(weight)*value for weight, value in zip((7, 32, 12, 32, 7), values)), D(0))/90
                return total
            uniform_on_triangle = cross_work(triangular, "uniform")
            triangle_on_uniform = cross_work(uniform, "outward_triangular")
            self.assertGreater(uniform_on_triangle, 0)
            self.close(uniform_on_triangle, triangle_on_uniform)

    def test_zero_rotation_quartic_curvature_and_free_tip_refinement(self):
        card, case = authored()
        with localcontext(M.CONTEXT):
            L, force = D(".3"), D(1)
            ei = D("7e10")*D(".03")*D(".003")**3/12
            q = force/L
            errors, tip_moments = [], []
            for mesh in (1, 2, 4, 8):
                result = M.solve(card, case, mesh)
                maximum_error = D(0)
                for element in result["element_fields"]:
                    for side, observed in enumerate(element["curvature_endpoints_per_m"]):
                        x = L*D(element["index"]+side)/mesh
                        exact_curvature = q*(L-x)**2/(2*ei)
                        maximum_error = max(maximum_error, abs(D(observed)-exact_curvature))
                tip_moment = ei*D(result["nodes"][-1]["curvature_inboard_per_m"])
                # At zero rotation the exact uniform-load solution is quartic.
                # Its cubic Hermite curvature endpoint error is -q*dx²/(12EI).
                # This is raw FE field error; support reaction is separate.
                self.close(maximum_error, q*(L/mesh)**2/(12*ei))
                self.close(tip_moment, -q*(L/mesh)**2/12)
                errors.append(maximum_error)
                tip_moments.append(abs(tip_moment))
            for values in (errors, tip_moments):
                for coarse, fine in zip(values, values[1:]):
                    self.close(coarse/fine, D(4))

    def test_linear_load_scaling(self):
        card, case = authored()
        case["rpm"] = "1200"
        a, b = M.solve(card, case, 8), M.solve(card, dict(case, total_force_N="2"), 8)
        with localcontext(M.CONTEXT):
            self.close(b["tip_deflection_m"], 2*D(a["tip_deflection_m"]))
            self.close(b["load_work_J"], 4*D(a["load_work_J"]))
            self.close(b["root_reaction_moment_N_m"], 2*D(a["root_reaction_moment_N_m"]))

    def test_both_curvature_traces_are_retained(self):
        card, case = authored()
        result = M.solve(card, case, 4)
        self.assertIsNone(result["nodes"][0]["curvature_inboard_per_m"])
        self.assertIsNone(result["nodes"][-1]["curvature_outboard_per_m"])
        for node in result["nodes"][1:-1]:
            self.assertIsNotNone(node["curvature_inboard_per_m"])
            self.assertIsNotNone(node["curvature_outboard_per_m"])
        self.assertNotEqual(result["nodes"][1]["curvature_inboard_per_m"], result["nodes"][1]["curvature_outboard_per_m"])

    def test_polynomial_extrema_include_interior(self):
        with localcontext(M.CONTEXT):
            parabola = [D(0), D(4), D(-4)]
            self.assertIn(D(".5"), M.candidates(parabola))
            cubic = [D(0), D(1), D(0), D(-1)]
            self.assertTrue(any(0 < x < 1 for x in M.candidates(cubic)))
            self.assertEqual(max(abs(M.at(parabola, x)) for x in M.candidates(parabola)), 1)

    def test_context_is_private_and_inputs_unchanged(self):
        card, case = authored()
        before = deepcopy(card), deepcopy(case)
        reference = M.solve(card, case, 4)
        old = getcontext().copy()
        try:
            getcontext().prec = 5
            self.assertEqual(M.solve(card, case, 4), reference)
        finally:
            from decimal import setcontext
            setcontext(old)
        self.assertEqual((card, case), before)

    def test_no_strength_pass_and_outside_domain_retained(self):
        card, case = authored()
        result = M.solve(card, dict(case, total_force_N="1000"), 8)
        self.assertEqual(result["status"], "outside_authored_1D_domain")
        self.assertIsNone(result["qualified_allowable_Pa"])
        self.assertIsNone(result["fatigue_damage"])
        self.assertIsNone(result["life"])
        self.assertFalse(result["physical_validation"])

    def test_invalid_domains_refuse(self):
        card, case = authored()
        for mesh in (0, 3, True, 512):
            with self.assertRaises(ValueError):
                M.solve(card, case, mesh)
        for bad in (dict(case, rpm="-1"), dict(case, total_force_N="NaN"), dict(case, total_force_N=True)):
            with self.assertRaises(ValueError):
                M.solve(card, bad, 4)
        card["material"]["qualified_allowable_Pa"] = "200e6"
        with self.assertRaises(ValueError):
            M.solve(card, case, 4)


if __name__ == "__main__":
    unittest.main()
