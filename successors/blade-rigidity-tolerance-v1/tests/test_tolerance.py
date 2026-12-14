from fractions import Fraction as Q
import unittest

from audit_tolerance import squared_bounds
from tolerance import form_bound, margin, refine_bracket


class RigidityToleranceTests(unittest.TestCase):
    def test_stationary_square_frequency_scales_with_rigidity(self):
        row = {"bending": Q(5), "mass": Q(2), "geometric": Q(3), "residual_squared": [0, 0, 0]}
        self.assertEqual(form_bound(row, Q(4, 5), 0, Q(0)), (Q(2), Q(2)))

    def test_quadratic_over_affine_matches_direct_derivation(self):
        p, z, b, q = Q(2), Q(1), Q(5), [Q(1), Q(-4), Q(4)]
        row = {"bending": p, "geometric": z, "mass": b, "residual_squared": q}
        a, beta = Q(11, 10), Q(1, 2)
        span = [Q(1, 7), Q(2, 3)]
        expected = [form_bound(row, a, x, beta) for x in span]
        self.assertEqual(squared_bounds((p, z, b, q), a, span, beta), expected)
        endpoints = [lower - upper for lower, upper in expected]
        self.assertEqual(margin(row, row, [a, a], beta, span), min(endpoints))
        self.assertIsNone(form_bound(row, a, Q(9), beta)[0])

    def test_unresolved_is_not_a_reversal(self):
        statuses = lambda ppm: "ordered" if ppm <= 18 else "reversed" if ppm >= 22 else "unresolved"
        self.assertEqual(refine_bracket(statuses, 40), (18, 22))


if __name__ == "__main__":
    unittest.main()
