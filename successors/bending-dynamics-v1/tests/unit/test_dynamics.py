"""Analytic/deliberate-error controls; no complete source study."""
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def card():
    return {'root_radius_m': '0', 'sections': [{'a': '0', 'b': '1', 'B': '1', 'mu': '1'}]}


class DynamicControls(unittest.TestCase):
    def test_01_uniform_compliance_trace(self):
        self.assertEqual(kernel.trace_constant(kernel.sections(card())), F(1, 12))

    def test_02_independent_trace(self):
        c = card()
        c['sections'] = [{'a': '0', 'b': '1/3', 'B': '2', 'mu': '3'}, {'a': '1/3', 'b': '1', 'B': '4', 'mu': '5'}]
        self.assertEqual(kernel.trace_constant(kernel.sections(c)), audit.card_moments(c)[0])

    def test_03_polynomial_mass_moments(self):
        _, _, mass = kernel.matrices(card())
        self.assertEqual(mass[0][0], F(1, 5))
        self.assertEqual(mass[1][3], F(1, 9))

    def test_04_polynomial_bending_moments(self):
        a, _, _ = kernel.matrices(card())
        self.assertEqual(a[0][0], 4)
        self.assertEqual(a[0][1], 6)

    def test_05_centrifugal_ground_state_trial(self):
        # For u=x², int(1-x²)/2 * (2x)^2 =4/15, int u²=1/5.
        _, g, m = kernel.matrices(card())
        self.assertEqual(g[0][0], F(4, 15))
        self.assertGreater(g[0][0], m[0][0])

    def test_06_quadrature_all_degree14(self):
        for power in range(15):
            self.assertEqual(audit.integrate(lambda x: x ** power, F(0), F(1)), F(1, power + 1))

    def test_07_independent_matrices(self):
        c = card()
        c['root_radius_m'] = '1/5'
        self.assertEqual(kernel.matrices(c), audit.card_moments(c)[1:])

    def test_08_split_uniform_invariance(self):
        c = card()
        c['sections'] = [{'a': '0', 'b': '1/2', 'B': '1', 'mu': '1'}, {'a': '1/2', 'b': '1', 'B': '1', 'mu': '1'}]
        self.assertEqual(kernel.matrices(c), kernel.matrices(card()))
        self.assertEqual(kernel.trace_constant(kernel.sections(c)), F(1, 12))

    def test_09_positive_definite_reversed(self):
        for a in [[[F(2), F(1)], [F(1), F(2)]], [[F(1), F(2)], [F(2), F(1)]]]:
            self.assertEqual(kernel.positive_definite(a), audit.reverse_positive(a))

    def test_10_zero_pivot_refused(self):
        for method in [kernel.positive_definite, audit.reverse_positive]:
            self.assertFalse(method([[F(0), F(0)], [F(0), F(1)]]))

    def test_11_analytic_generalized_eigenvalue(self):
        a, m = [[F(2), F(0)], [F(0), F(12)]], [[F(2), F(0)], [F(0), F(3)]]
        lo, hi = kernel.ritz_bracket(a, m)
        self.assertLessEqual(lo, 1)
        self.assertEqual(hi, 1)
        self.assertEqual([str(lo), str(hi)], audit.bracket(a, m))

    def test_12_nested_Ritz(self):
        a, _, m = kernel.matrices(card())
        values = [kernel.ritz_bracket([r[:d] for r in a[:d]], [r[:d] for r in m[:d]])[1] for d in [2, 4, 6]]
        self.assertTrue(12 < values[2] <= values[1] <= values[0] < 13)

    def test_13_zero_frequency_error(self):
        self.assertEqual(kernel.error_decision(F(12), F(13), F(0), F(0)), {'status': 'UNIFORM_ERROR_BUDGET_CERTIFIED', 'error_norm_interval': ['0', '0']})

    def test_14_budget_equality_certified(self):
        self.assertEqual(kernel.error_decision(F(11), F(12), F(1), F(1, 10))['status'], 'UNIFORM_ERROR_BUDGET_CERTIFIED')

    def test_15_uniform_refutation(self):
        a = kernel.error_decision(F(11), F(12), F(1), F(1, 20))
        self.assertEqual(a['status'], 'UNIFORM_ERROR_BUDGET_REFUTED')
        self.assertEqual((a['status'], a['error_norm_interval']), audit.decision(F(11), F(12), F(1), F(1, 20)))

    def test_16_error_gap_retained(self):
        self.assertEqual(kernel.error_decision(F(11), F(12), F(1), F(19, 200))['status'], 'UNIFORM_ERROR_BUDGET_UNRESOLVED')

    def test_17_frequency_gap_retained(self):
        self.assertEqual(kernel.error_decision(F(11), F(12), F(23, 2), F(1))['status'], 'FIRST_MODE_SEPARATION_UNRESOLVED')

    def test_18_above_first_is_not_resonance_claim(self):
        self.assertEqual(kernel.error_decision(F(11), F(12), F(12), F(1))['status'], 'NOT_BELOW_FIRST_MODE')

    def test_19_square_roots_independent(self):
        for v in [F(0), F(1), F(2), F(9, 4), F(1, 7), F(1234567)]:
            audit.validate_root(kernel.square_root_box(v), v)

    def test_20_negative_stiffness_refused(self):
        c = card()
        c['sections'][0]['B'] = '-1'
        with self.assertRaises(ValueError):
            kernel.sections(c)

    def test_21_disconnected_geometry_refused(self):
        c = card()
        c['sections'].append({'a': '2', 'b': '3', 'B': '1', 'mu': '1'})
        with self.assertRaises(ValueError):
            kernel.sections(c)

    def test_22_mass_and_rigidity_scale(self):
        c = card()
        c['sections'][0].update(B='3', mu='3')
        self.assertEqual(kernel.trace_constant(kernel.sections(c)), F(1, 12))
        a, g, m = kernel.matrices(c)
        for x, y in zip([a, g, m], kernel.matrices(card()), strict=True):
            self.assertEqual(x, [[3 * z for z in row] for row in y])

    def test_23_length_scale_trace(self):
        c = card()
        c['sections'][0]['b'] = '2'
        self.assertEqual(kernel.trace_constant(kernel.sections(c)), F(4, 3))

    def test_24_strict_JSON(self):
        for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}']:
            with self.assertRaises(ValueError):
                record.decode(raw)


if __name__ == '__main__':
    unittest.main()
