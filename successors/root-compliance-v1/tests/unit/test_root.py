"""Authored T2 physics, interval and independent FE controls; no source matrix."""
from decimal import localcontext
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import elastic
import finite_elements as fe
from source import I, arithmetic


class RootControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = elastic.root(F(1), width=F('1e-20'))

    def test_root_signs(self):
        r = self.record
        self.assertLess(F(r['endpoint_residuals'][0][1]), 0)
        self.assertGreater(F(r['endpoint_residuals'][1][0]), 0)

    def test_root_registered_width(self):
        self.assertLessEqual(F(self.record['width_exact']), F('1e-20'))

    def test_root_scalar_equation(self):
        lo, hi = map(F, self.record['z_exact']); z = float((lo + hi) / 2)
        self.assertLess(abs(z * math.tan(z) - 1), 1e-14)

    def test_finite_spring_lowers_clamped_frequency(self):
        r = I(*elastic.quantities(self.record)['frequency_ratio'])
        self.assertGreater(r.lo, 0); self.assertLess(r.hi, 1)

    def test_support_monotonicity(self):
        stiff = elastic.root(F(10), width=F('1e-20'))
        self.assertLess(F(self.record['z_exact'][1]), F(stiff['z_exact'][0]))

    def test_free_and_negative_support_are_not_finite_registered_inputs(self):
        for k in [F(0), F(-1), F(1, 100), F(10 ** 7)]:
            with self.assertRaises(ValueError):
                elastic.root(k)

    def test_resource_exhaustion_refused(self):
        with self.assertRaises(ValueError):
            elastic.root(F(1), limit=1)

    def test_ambient_decimal_context_does_not_change_root(self):
        with localcontext() as context:
            context.prec = 7
            changed = elastic.root(F(1), width=F('1e-20'))
        self.assertEqual(changed, self.record)

    def test_pi_encloses_float_to_float_accuracy(self):
        p = arithmetic.pi_bounds()
        self.assertLess(abs(float(p.lo) - math.pi), 1e-15)
        self.assertLess(F(p.hi) - F(p.lo), F('1e-58'))

    def test_signature_identity(self):
        z = I(*self.record['z_exact']); s = elastic.signature(z)
        equivalent = z.square() * 2
        self.assertLessEqual(s.lo, equivalent.hi); self.assertGreaterEqual(s.hi, equivalent.lo)

    def test_signature_strictly_increases(self):
        a = elastic.signature(I(F(1, 4))); b = elastic.signature(I(F(1, 2)))
        self.assertLess(a.hi, b.lo)

    def test_signature_analytic_derivative_positive(self):
        for z in [.1, .5, 1., 1.5]:
            derivative = 2 * z + 1 / math.tan(z) - z / math.sin(z) ** 2
            self.assertGreater(derivative, 0)

    def test_same_frequency_material_family_identity(self):
        r2 = I(*elastic.quantities(self.record)['apparent_G_over_true_G'])
        product = r2 * (I(1) / r2)
        self.assertLessEqual(product.lo, 1); self.assertGreaterEqual(product.hi, 1)

    def test_forward_and_inverse_nu_are_different_experiments(self):
        nu = F(1, 3); r2 = I(*elastic.quantities(self.record)['apparent_G_over_true_G'])
        apparent = (1 + nu) * (I(1) / r2) - 1
        compatible = (1 + nu) * r2 - 1
        self.assertGreater(apparent.lo, nu); self.assertLess(compatible.hi, nu)

    def test_frequency_and_G_bias_thresholds_differ(self):
        a = elastic.threshold('frequency_relative', F(1, 100))
        b = elastic.threshold('apparent_G_relative', F(1, 100))
        self.assertLess(F(a['minimum_kappa_enclosure'][1]), F(b['minimum_kappa_enclosure'][0]))

    def test_log_Q_threshold_matches_budget(self):
        threshold = elastic.threshold('log_Q_absolute', F(1, 100))
        z = I(*threshold['target_z_enclosure']); r2 = (2 * z / arithmetic.pi_bounds()).square()
        logged = elastic.logarithm(r2)
        self.assertLessEqual(logged.lo, -F(1, 100)); self.assertGreaterEqual(logged.hi, -F(1, 100))

    def test_log_domain_refused(self):
        with self.assertRaises(ValueError):
            elastic.logarithm(I(0))

    def test_invalid_bias_kind_or_tolerance_refused(self):
        for kind, e in [('bad', F(1, 10)), ('frequency_relative', F(0)), ('frequency_relative', F(1))]:
            with self.assertRaises(ValueError):
                elastic.threshold(kind, e)

    def test_single_element_analytic_generalized_eigenvalue(self):
        result = fe.first(F(1), 1); lo, hi = map(F, result['lambda_exact'])
        expected = 8 - math.sqrt(52)
        self.assertLess(float(lo), expected); self.assertGreater(float(hi), expected)

    def test_exact_FE_bracket_counts(self):
        result = fe.first(F(10), 8)
        self.assertEqual(result['exact_inertia_counts'], [0, 1])

    def test_static_FE_compliance_is_exact(self):
        for k in [F(1, 10), F(1), F(100)]:
            self.assertEqual(fe.static_compliance(k, 8), 1 + 1 / k)

    def test_FE_refinement_approaches_continuum(self):
        coarse = fe.first(F(1), 8); fine = fe.first(F(1), 16)
        self.assertGreater(F(coarse['lambda_exact'][0]), F(fine['lambda_exact'][1]))

    def test_prospective_signature_roundtrip(self):
        s = elastic.signature(I(*self.record['z_exact']))
        value = float((F(s.lo) + F(s.hi)) / 2)
        self.assertLess(abs(fe.invert_signature(value) - 1), 1e-12)

    def test_inverse_boundary_is_not_a_finite_support_reading(self):
        for value in [1., math.pi ** 2 / 4, 3.]:
            with self.assertRaises(ValueError):
                fe.invert_signature(value)


if __name__ == '__main__':
    unittest.main()

