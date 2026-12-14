from fractions import Fraction as Q
import unittest

from run_correlation import enclose, min_upper_envelope


class EnvelopeTests(unittest.TestCase):
    def test_intersection_can_minimize_the_envelope(self):
        self.assertEqual(min_upper_envelope([(Q(0), Q(2)), (Q(1), Q(0))]), Q(2, 3))

    def test_minimum_can_occur_at_the_pair_speed_saturation(self):
        def fixed(profile, n):
            f = 1+n*n if profile else 3+n*n/2
            return f, f

        plan = {"secant_pad_rpm": 1, "halfwidth_resolution_Hz": "1/20000", "maximum_splits_per_gap": 16}
        low, high = enclose(plan, fixed, (Q(1), Q(3)), Q(1), (Q(0), Q(4)), 0, Q(1), Q(1))["minimum_gap_Hz"]
        self.assertLessEqual(low, -5)
        self.assertEqual(high, -5)
        self.assertLess(high-low, Q(1, 10000))
