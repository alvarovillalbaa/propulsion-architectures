"""Exposed algebra/interval controls;not metrology or measured identification."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import model;import record;import audit

P=record.load(record.HERE/'protocol.json')
SOURCE=record.load(record.OWNER/'successors/root-inertia-v1/results/study.json')['rows']


def forward(i=0):
    r=SOURCE[i];return model.infer(r['kappa_exact'],r['mu_exact'],[m['beta_exact'] for m in r['modes'][:2]],P)


class TwoModeControls(unittest.TestCase):
    def test_01_addition(self):self.assertTrue((model.I(1,2)+model.I(3,4)).contains(Q(5)))
    def test_02_multiply_signed(self):self.assertEqual((model.I(-2,3)*model.I(-4,5)).dump(),['-12','15'])
    def test_03_square_across_zero(self):self.assertEqual(model.I(-2,3).square().dump(),['0','9'])
    def test_04_divide_refuses_zero(self):
        with self.assertRaises(ValueError):model.I(1)/model.I(-1,1)
    def test_05_outward_thirds(self):
        b=model.I(1)/3;self.assertLessEqual(b.lo,Q(1,3));self.assertGreaterEqual(b.hi,Q(1,3))
    def test_06_reversed_interval(self):
        with self.assertRaises(ValueError):model.I(2,1)
    def test_07_exact_rational_factorization(self):self.assertEqual(audit.rational_checks('1','0',[['1','1'],['3','3']]),11)
    def test_08_positive_determinant(self):self.assertGreater(Q(forward()['determinant'][0]),0)
    def test_09_rigid_support_identity(self):self.assertLessEqual(Q(forward(-1)['identity_max_interval_width']),Q(P['identity_interval_width_max']))
    def test_10_fixed_pair_mu_increases(self):self.assertGreater(Q(forward()['mu_prime_fixed_pair'][0]),0)
    def test_11_second_frequency_decreases(self):self.assertLess(Q(forward()['second_log_frequency_prime_fixed_pair'][1]),0)
    def test_12_scale_forward(self):
        for pair,q in zip(forward()['scale_forward'],[-2,1,1]):self.assertTrue(model.I(*pair).contains(q))
    def test_13_scale_inverse(self):
        for pair,q in zip(forward()['scale_inverse'],[2,2,0]):self.assertTrue(model.I(*pair).contains(q))
    def test_14_zero_noise(self):
        box=model.noise('1/10','0',forward(),{'id':'zero','radii':['0']*3},P);self.assertEqual(box['parameter_radius_bounds'],[['0','0']]*3)
    def test_15_all_vertices_retained(self):
        box=model.noise('1/10','0',forward(),{'id':'test','radii':['1/10000']*3},P);self.assertEqual(len(box['vertices']),8)
    def test_16_boundary_negative_steps_preserved(self):
        box=model.noise('1/10','0',forward(),{'id':'test','radii':['1/10000']*3},P);self.assertTrue(any(v['root_inertia_step_status']=='NEGATIVE_MU' for v in box['vertices']));self.assertFalse(box['negative_mu_steps_clipped'])
    def test_17_invalid_inertia(self):
        with self.assertRaises(ValueError):model.infer(1,-1,[['1','1'],['3','3']],P)
    def test_18_invalid_support(self):
        with self.assertRaises(ValueError):model.infer(0,0,[['1','1'],['3','3']],P)
    def test_19_mode_order_refusal(self):
        with self.assertRaises(ValueError):model.infer(1,0,[['3','3'],['1','1']],P)
    def test_20_readout_radius_refusal(self):
        with self.assertRaises(ValueError):model.noise('1/10','0',forward(),{'id':'test','radii':['-1','0','0']},P)


if __name__=='__main__':unittest.main()
