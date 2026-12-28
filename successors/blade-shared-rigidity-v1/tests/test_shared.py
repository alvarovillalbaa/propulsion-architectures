from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_shared import check_cover, local
from audit_root import local as original_local
from run_shared import corner_gap, polynomial_product


class SharedRigidityTests(unittest.TestCase):
    def test_scaled_integer_convolution_matches_rational_product(self):
        a=[Q(1, 3),Q(-5, 12)]
        b=[Q(-2, 7),Q(1, 10),Q(0)]
        self.assertEqual(polynomial_product(a,b),[Q(-2,21),Q(16,105),Q(-1,24),Q(0)])

    def test_local_integrals_match_the_unscaled_reference(self):
        cells=((Q(0),Q(1,3),Q(2),()),(Q(1,3),Q(1),Q(1),()))
        args=(cells,Q(1,10),Q(1,5),[Q(2),Q(-1)],Q(1,4))
        self.assertEqual(local(*args),original_local(*args))

    def test_reference_cost_includes_actual_to_reference_multiplier(self):
        slow={"elastic":Q(4),"mass":Q(1),"geometric":Q(1),"numerator":[Q(0)]}
        fast={"elastic":Q(5),"mass":Q(1),"geometric":Q(1),"numerator":[Q(1,10)]}
        self.assertEqual(corner_gap(slow,fast,Q(2),Q(2),Q(1),Q(0),Q(1,20)),Q(6,5))
        self.assertIsNone(corner_gap(slow,fast,Q(2),Q(2),Q(1),Q(0),Q(1,10)))

    def test_closed_rectangle_cover_includes_a_nonmatching_boundary(self):
        rects=[((0,1),(0,2)),((1,2),(0,1)),((1,2),(1,2))]
        check_cover(rects,[0,2],[0,2])
        with self.assertRaises(ValueError):
            check_cover(rects[:-1],[0,2],[0,2])


if __name__=="__main__":
    unittest.main()
