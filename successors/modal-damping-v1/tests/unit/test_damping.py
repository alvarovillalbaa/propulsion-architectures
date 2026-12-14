"""T1 phasor/monotonicity identities and T2 authored interval controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


class Damping(unittest.TestCase):
    def test_undamped_scalar_value(self):
        self.assertEqual(kernel.squared_error(4, 1, 0), Q(1, 9))

    def test_damped_scalar_value(self):
        self.assertEqual(kernel.squared_error(3, 1, 2), Q(5, 8))

    def test_static_identity_at_arbitrary_rate(self):
        for alpha in [0, Q(1, 10), 1, 100]:
            self.assertEqual(kernel.squared_error(3, 0, alpha), 0)

    def test_complex_response_components_match_error(self):
        for lam, t, a in [(4, 1, 2), (3, 1, 7), (10, 4, 3)]:
            denominator = Q(lam-t)**2+Q(a*a*t)
            real_error = Q(lam)*(lam-t)/denominator-1
            imaginary_squared = Q(lam*lam*a*a*t)/denominator**2
            self.assertEqual(real_error**2+imaginary_squared, kernel.squared_error(lam, t, a))

    def test_normalized_independent_arithmetic(self):
        for lam, t, a in [(4, 1, 2), (9, 3, Q(1, 3)), (2, 1, 0), (8, 0, 7)]:
            self.assertEqual(kernel.squared_error(lam, t, a), audit.normalized(lam, t, a))

    def test_damping_difference_factorization(self):
        for lam, t in [(4, 1), (2, 1), (Q(3, 2), 1), (8, 0)]:
            a, b = Q(1, 3), Q(7, 3)
            d1 = (lam-t)**2+a*a*t
            d2 = (lam-t)**2+b*b*t
            expected = (b*b-a*a)*t*lam*(lam-2*t)/(d1*d2)
            self.assertEqual(kernel.squared_error(lam, t, b)-kernel.squared_error(lam, t, a), expected)

    def test_error_increases_with_damping_below_half_squared_mode(self):
        self.assertLess(kernel.squared_error(4, 1, 1), kernel.squared_error(4, 1, 2))

    def test_error_decreases_with_damping_above_half_squared_mode(self):
        self.assertGreater(kernel.squared_error(Q(3, 2), 1, 1), kernel.squared_error(Q(3, 2), 1, 2))

    def test_exact_half_squared_mode_error_one(self):
        for a in [0, Q(1, 5), 1, 100]:
            self.assertEqual(kernel.squared_error(2, 1, a), 1)

    def test_higher_modes_have_smaller_error(self):
        for rate in [0, 1, 10, 100]:
            values = [kernel.squared_error(lam, 1, rate) for lam in [Q(3, 2), 2, 3, 10]]
            self.assertTrue(all(a >= b for a, b in zip(values, values[1:])))

    def test_high_rate_error_tends_towards_one_from_below(self):
        self.assertLess(kernel.squared_error(4, 1, 100), 1)
        self.assertGreater(kernel.squared_error(4, 1, 100), kernel.squared_error(4, 1, 10))

    def test_high_rate_error_tends_towards_one_from_above(self):
        self.assertGreater(kernel.squared_error(Q(3, 2), 1, 100), 1)
        self.assertLess(kernel.squared_error(Q(3, 2), 1, 100), kernel.squared_error(Q(3, 2), 1, 10))

    def test_complete_rate_and_spectral_box_contains_interior_values(self):
        row = kernel.enclose([Q(3, 2), 4], 1, [Q(1, 10), 10])
        for lam in [Q(3, 2), Q(7, 4), 2, 3, 4]:
            for a in [Q(1, 10), Q(1, 5), 1, 5, 10]:
                value = kernel.squared_error(lam, 1, a)
                self.assertLessEqual(row['best_squared_error_interval'][0], value)
                self.assertLessEqual(value, row['worst_squared_error_interval'][1])

    def test_best_and_worst_at_exact_lambda_are_endpoint_extrema(self):
        row = kernel.enclose([4, 4], 1, [1, 10])
        self.assertEqual(row['best_squared_error_interval'], [kernel.squared_error(4, 1, 1)]*2)
        self.assertEqual(row['worst_squared_error_interval'], [kernel.squared_error(4, 1, 10)]*2)

    def test_normalized_independent_enclosure(self):
        for interval in [[3, 4], [Q(3, 2), Q(7, 4)], [Q(3, 2), 4], [2, 2]]:
            self.assertEqual(kernel.enclose(interval, 1, [0, 10]), audit.enclosure(interval, 1, [0, 10]))

    def test_undamped_interval_is_parent_squared_formula(self):
        row = kernel.enclose([3, 4], 1, [0, 0])
        self.assertEqual(row['worst_squared_error_interval'], [Q(1, 9), Q(1, 4)])
        self.assertEqual(row['best_squared_error_interval'], row['worst_squared_error_interval'])

    def test_below_mode_robust_budget(self):
        row = kernel.enclose([100, 100], 1, [0, 1])
        self.assertEqual(kernel.decision(row, Q(1, 10)), 'ROBUST_UNIFORM_BUDGET_CERTIFIED')

    def test_some_rate_refutation(self):
        row = kernel.enclose([100, 100], 1, [0, 100])
        self.assertEqual(kernel.decision(row, Q(1, 10)), 'SOME_RATE_UNIFORM_BUDGET_REFUTED')

    def test_all_rate_refutation(self):
        row = kernel.enclose([4, 4], 1, [0, 100])
        self.assertEqual(kernel.decision(row, Q(1, 10)), 'ALL_RATE_UNIFORM_BUDGET_REFUTED')

    def test_spectral_width_can_leave_budget_unresolved(self):
        row = kernel.enclose([3, 10], 1, [0, 0])
        self.assertEqual(kernel.decision(row, Q(1, 5)), 'UNIFORM_BUDGET_UNRESOLVED')

    def test_budget_equality_is_certified(self):
        row = kernel.enclose([4, 4], 1, [0, 0])
        self.assertEqual(kernel.decision(row, Q(1, 3)), 'ROBUST_UNIFORM_BUDGET_CERTIFIED')

    def test_refutation_uses_strict_lower_inequality(self):
        row = kernel.enclose([3, 4], 1, [0, 0])
        self.assertEqual(kernel.decision(row, Q(1, 3)), 'UNIFORM_BUDGET_UNRESOLVED')

    def test_positive_damping_does_not_admit_unseparated_frequency(self):
        row = kernel.enclose([2, 4], 3, [1, 100])
        self.assertEqual(row['separation'], 'SEPARATION_UNRESOLVED')
        self.assertIsNone(row['worst_squared_error_interval'])

    def test_first_mode_upper_equality_remains_unavailable(self):
        row = kernel.enclose([2, 4], 4, [1, 100])
        self.assertEqual(kernel.decision(row, 1), 'NOT_BELOW_FIRST_MODE')

    def test_effect_increase_is_certified_by_lower_spectrum(self):
        self.assertEqual(kernel.enclose([3, 4], 1, [0, 1])['positive_rate_effect'], 'INCREASES_FOR_POSITIVE_RATE')

    def test_effect_decrease_is_certified_by_upper_spectrum(self):
        self.assertEqual(kernel.enclose([Q(3, 2), Q(7, 4)], 1, [0, 1])['positive_rate_effect'], 'DECREASES_FOR_POSITIVE_RATE')

    def test_spectral_crossing_leaves_effect_unresolved(self):
        self.assertEqual(kernel.enclose([Q(3, 2), 4], 1, [0, 1])['positive_rate_effect'], 'EFFECT_SIGN_UNRESOLVED')

    def test_singleton_effect_is_constant(self):
        self.assertEqual(kernel.enclose([2, 2], 1, [0, 1])['positive_rate_effect'], 'INDEPENDENT_ERROR_ONE')

    def test_negative_rate_refused(self):
        with self.assertRaises(ValueError):
            kernel.enclose([3, 4], 1, [-1, 0])

    def test_inverted_rate_interval_refused(self):
        with self.assertRaises(ValueError):
            kernel.enclose([3, 4], 1, [2, 1])

    def test_negative_squared_frequency_refused(self):
        with self.assertRaises(ValueError):
            kernel.enclose([3, 4], -1, [0, 1])

    def test_invalid_spectrum_refused(self):
        for interval in [[0, 1], [3, 2]]:
            with self.assertRaises(ValueError):
                kernel.enclose(interval, 1, [0, 1])

    def test_unavailable_independent_parity(self):
        for t in [3, 4, 5]:
            row = kernel.enclose([2, 4], t, [0, 1])
            other = audit.enclosure([2, 4], t, [0, 1])
            self.assertEqual(row, other)
            self.assertEqual(kernel.decision(row, Q(1, 100)), audit.classify(other, Q(1, 100)))

    def test_duplicate_json_key_refused(self):
        with self.assertRaises(ValueError):
            record.decode(b'{"a":0,"a":1}')


if __name__ == '__main__':
    unittest.main()
