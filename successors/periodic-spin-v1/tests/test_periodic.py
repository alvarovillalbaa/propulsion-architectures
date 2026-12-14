from fractions import Fraction as Q
from unittest import TestCase

from beam import orthogonal, product, state_matrix
from intervals import characteristic, classify, exponential, multiply


class PeriodicSpinTests(TestCase):
    def test_analytical_quarter_period_multiplier(self):
        pi = Q("3.1415926535897932384626433832795028841971693993751")
        low = exponential([[0,1],[-1,0]], pi/2, 36)
        high = exponential([[0,1],[-4,0]], pi/4, 36)
        facts = classify(characteristic(multiply(high,low)))
        self.assertEqual(facts["classification"], "real_growth")
        a,b = facts["growing_multiplier_magnitude_bounds"]["-1"]
        self.assertLess(a, 2)
        self.assertGreater(b, 2)

    def test_mass_orthogonality_and_rayleigh_example(self):
        basis = orthogonal(3)
        self.assertTrue(all(product(a,b,{0:1},0)==0 for i,a in enumerate(basis) for b in basis[i+1:]))
        self.assertEqual(state_matrix(1,Q(1,9),Q(0),Q(0))[1][0], -Q(5,4))

    def test_constant_damped_bending_decays(self):
        a = state_matrix(3,Q(1,9),Q(13),Q(1,4))
        facts = classify(characteristic(exponential(a,Q(1,2),36)))
        self.assertEqual(facts["classification"], "decay")
        self.assertEqual(len(facts["schur_margin_lower_dyadic"]),6)
