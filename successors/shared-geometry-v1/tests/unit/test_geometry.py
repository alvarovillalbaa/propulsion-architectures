"""T2 distinct authored fixtures;no registered geometry or parent eigenvectors."""
import unittest
from fractions import Fraction as F
import geometry as g
import reference as r


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.card={'geometry':{'span_m':'0.7','thickness_m':'0.004','chord_m':'0.03','root_radius_m':'0.06'}}
        self.H=[g.flap_row(F(1,100),F(-1,300),F(1,20)),g.flap_row(F(1,120),F(-1,400),F(1,25)),[F(-1),F(9,10),F(-9,10),F(0)]]
        self.profiles=[dict(name=n,log_budget='0.002') for n in ['exact_geometry','common_scale','independent_dimensions','common_scale_plus_shape']]

    def model(self):return g.design('0.01',str(F(1,120)),'0.3',self.H,['0.00002'],self.profiles)
    def test_flap_homogeneity(self):self.assertEqual(sum(self.H[0]),-1)
    def test_chord_cancels_flap(self):self.assertEqual(self.H[1][2],0)
    def test_primary_shape_homogeneity(self):self.assertEqual(sum(map(F,g.torsion_shape(self.card,16)['geometry_row_exact'])),-1)
    def test_prandtl_contains_point(self):
        b=r.prandtl_shape(self.card,8);x=F(g.torsion_shape(self.card,128)['thickness_log_derivative_exact'])
        self.assertLess(F(b['thickness_log_derivative_lower_exact']),x);self.assertLess(x,F(b['thickness_log_derivative_upper_exact']))
    def test_inverse_independent(self):
        d=self.model();self.assertEqual(r.inverse(d['material_J_exact']),[[F(v) for v in row] for row in d['inverse_exact']])
    def test_uniform_scale_cancels_nu(self):
        b=self.model()['error_boxes'][1];self.assertEqual(F(b['nu_error_row_exact'][-1]),0)
    def test_full_nulls(self):
        d=self.model()
        for v in d['full_null_vectors_exact']:
            for row in d['full_J_exact']:self.assertEqual(sum(F(a)*F(b) for a,b in zip(row,v)),0)
    def test_attaining_witnesses(self):
        for b in self.model()['error_boxes']:
            for w in b['attaining_witnesses']:self.assertEqual(F(w['target_error_exact']),w['sign']*F(b['target_radii_exact'][w['target']]))
    def test_unknown_profile_denied(self):
        with self.assertRaises(ValueError):g.profile('invented','0.01')
    def test_rank_deficient_denied(self):
        with self.assertRaises(ValueError):g.design('0.01','0.01','0.3',self.H,['0.0001'],self.profiles)


if __name__=='__main__':unittest.main()
