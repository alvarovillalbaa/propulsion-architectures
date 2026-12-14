from fractions import Fraction as Q
import unittest

from audit import audit_level, positive
from balance import continuum, optimize, positive_quadratic


class DensityBoundsTests(unittest.TestCase):
    def test_exact_dual_for_fixed_first_moment(self):
        dual = (Q(-1,8),Q(1,2))
        band,roots = continuum(dual,(Q(-1,2),Q(1)),Q(1,2),20)
        self.assertEqual(band,(Q(3,32),Q(3,32)))
        self.assertEqual(roots,[Q(1,4),Q(3,4)])

    def test_discrete_primal_certificate_matches_direct_integration(self):
        stations = tuple(Q(i,4) for i in range(5))
        rec,_ = optimize(stations,(Q(-1,2),Q(1)),Q(1,2),2,48)
        self.assertEqual(rec["attained"],Q(3,32))
        self.assertEqual(rec["density_fraction_of_cap"],[1,0,0,1])
        self.assertEqual(audit_level(rec,Q(1,2),lambda x:x-Q(1,2),2)[0],Q(3,32))

    def test_added_inertia_constraint_reduces_attainable_variation(self):
        grid = tuple(Q(i,4) for i in range(5))
        rec,_ = optimize(grid,(Q(-1,2),Q(1)),Q(1,2),3,48)
        self.assertLess(rec["attained"],Q(3,32))
        audit_level(rec,Q(1,2),lambda x:x-Q(1,2),3)

    def test_independent_quadratic_root_enclosure_is_tighter(self):
        polynomial = (Q(-1,2),Q(0),Q(1))
        loose = positive_quadratic(polynomial,Q(0),Q(1),48)
        tight = positive(polynomial,Q(0),Q(1))
        self.assertLessEqual(loose[0],tight[0])
        self.assertLessEqual(tight[1],loose[1])
        self.assertGreater(tight[0],0)

    def test_positive_integral_at_non_crossing_double_root(self):
        self.assertEqual(positive((Q(1,4),Q(-1),Q(1)),Q(0),Q(1)),(Q(1,12),Q(1,12)))
        self.assertEqual(positive((Q(-1,4),Q(1),Q(-1)),Q(0),Q(1)),(0,0))


if __name__=="__main__":
    unittest.main()
