from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_direct import BEAM, FORMS, at_spring, build, polynomial_product


class DirectResidualTest(unittest.TestCase):
    def test_coefficients_agree_with_direct_integration_for_two_slabs(self):
        cells = ((Q(0), Q(1, 3), Q(2), (Q(1), Q(0), Q(-1, 2))),
                 (Q(1, 3), Q(1), Q(1), (Q(1), Q(0), Q(-1))))
        for theta, curvature in ((Q(1, 7), [Q(2), Q(-1, 3), Q(1, 8)]),
                                 (Q(1), [Q(0)]), (Q(0), [Q(1), Q(-2)])):
            family = build(cells, theta, curvature, BEAM, polynomial_product)
            for spring in (Q(1, 9), Q(2), Q(12, 5), Q(3)):
                direct = at_spring(family, spring, BEAM.value)
                legacy = FORMS(cells, theta, curvature, spring, polynomial_product)
                self.assertEqual(direct, {"theta": theta, "g": curvature} | legacy)

    def test_nonpositive_spring_is_rejected(self):
        cells = ((Q(0), Q(1), Q(1), (Q(1), Q(0), Q(-1))),)
        family = build(cells, Q(1), [Q(1)], BEAM, polynomial_product)
        with self.assertRaises(ValueError):
            at_spring(family, Q(0), BEAM.value)
