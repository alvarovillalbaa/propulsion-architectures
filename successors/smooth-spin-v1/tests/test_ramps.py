from fractions import Fraction as Q
import sys
import unittest

from run import PARENT, plateau_times

sys.path.insert(0, str(PARENT))
from intervals import UNIT, identity
from ramps import difference, local_generator, transition


class RampTests(unittest.TestCase):
    def test_commuting_linear_generator_encloses_exact_shear(self):
        a = [[0, 2], [0, 0]]
        b = [[0, 6], [0, 0]]
        actual, steps = transition(a, b, Q(3,8), 48, 4, 2)
        shear = Q(3,2)*UNIT
        self.assertLessEqual(actual[0][1].low, shear)
        self.assertGreaterEqual(actual[0][1].high, shear)
        self.assertLess(actual[0][1].high-actual[0][1].low, UNIT//10**20)
        self.assertGreater(steps,1)

    def test_zero_duration_identity(self):
        self.assertEqual(transition([[1]], [[2]], Q(0), 48, 4, 2), (identity(1),0))

    def test_cubic_values_and_matching_endpoint_tangents(self):
        start = [[Q(2)]]
        end = [[Q(6)]]
        a, b, c, d = (matrix[0][0] for matrix in local_generator(start, difference(end,start), Q(0), Q(1), Q(1)))
        self.assertEqual((a,b,a+b+c+d,b+2*c+3*d), (2,0,6,0))
        self.assertEqual(a+b/2+c/3+d/4,4)

    def test_period_and_plateau_invariants(self):
        low, high, ramp = Q(1,4), Q(1,8), Q(1,8)
        a, b = plateau_times(low,high,ramp,"hold_period")
        self.assertEqual((a,b), (Q(1,8),0))
        self.assertEqual(a+b+2*ramp,low+high)
        lambda_lo, lambda_hi = 2, 8
        self.assertEqual(a*lambda_lo+b*lambda_hi+ramp*(lambda_lo+lambda_hi),
                         low*lambda_lo+high*lambda_hi)
        self.assertEqual(plateau_times(low,high,ramp,"hold_plateaus"), (low,high))
        with self.assertRaises(ValueError):
            plateau_times(low,high,2*ramp,"hold_period")


if __name__ == "__main__":
    unittest.main()
