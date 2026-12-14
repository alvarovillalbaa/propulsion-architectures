"""T2 exact window-normalizer,endpoint and horizon controls;no source matrix."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import kernel
PI=Q(314159,100000);H=Q(1,10);B=Q(1,5);LIMIT=['1/20','1/10'];PERIOD=['1','1']
class Controls(unittest.TestCase):
    def test_upward_grid(self):self.assertTrue(Q(1,3)<=kernel.up(Q(1,3),8)<Q(1,3)+Q(1,256))
    def test_same_coefficient_algebra(self):self.assertEqual(kernel.coefficients(Q(1,3),Q(2,3),1,4),audit.rebuilt_coefficients(Q(1,3),Q(2,3),1,4,128))
    def test_coefficient_order(self):
        h,b,_=kernel.coefficients(Q(1,3),Q(2,3),1,4);self.assertLess(h,b)
    def test_separation_refusal(self):
        with self.assertRaises(ValueError):kernel.coefficients(1,2,4,4)
    def test_normalizer_half(self):self.assertEqual(kernel.envelope(LIMIT,H,B,Q(1,2),kernel.FIXED,PI)['reference_sine_mean_factor_interval'],[1,1])
    def test_normalizer_whole(self):self.assertEqual(kernel.envelope(LIMIT,H,B,1,kernel.FIXED,PI)['method'],'EXACT_HALF_CYCLE_REFERENCE')
    def test_quarter_not_exact(self):self.assertNotEqual(kernel.envelope(LIMIT,H,B,Q(1,4),kernel.FIXED,PI)['reference_sine_mean_factor_interval'],[1,1])
    def test_tail_not_exact_at_whole_boundary(self):self.assertNotEqual(kernel.envelope(LIMIT,H,B,1,kernel.TAIL,PI)['reference_sine_mean_factor_interval'],[1,1])
    def test_tail_wider_than_half_point(self):self.assertGreater(kernel.envelope(LIMIT,H,B,1,kernel.TAIL,PI)['squared_error_from_long_time_upper'],kernel.envelope(LIMIT,H,B,1,kernel.FIXED,PI)['squared_error_from_long_time_upper'])
    def test_small_denominator_refused(self):
        with self.assertRaises(ValueError):kernel.envelope(LIMIT,H,B,Q(1,10),kernel.TAIL,PI)
    def test_zero_duration_refused(self):
        with self.assertRaises(ValueError):kernel.envelope(LIMIT,H,B,0,kernel.FIXED,PI)
    def test_nested_tail(self):self.assertGreater(kernel.envelope(LIMIT,H,B,1,kernel.TAIL,PI)['squared_error_from_long_time_upper'],kernel.envelope(LIMIT,H,B,2,kernel.TAIL,PI)['squared_error_from_long_time_upper'])
    def test_upper_equality_certifies(self):self.assertEqual(kernel.classify(['0','1/100'],'1/10'),kernel.CERT)
    def test_lower_equality_not_refute(self):self.assertEqual(kernel.classify(['1/100','1/20'],'1/10'),kernel.OPEN)
    def test_strict_lower_refutes(self):self.assertEqual(kernel.classify(['1/50','1/20'],'1/10'),kernel.REF)
    def test_no_margin_horizon(self):self.assertIsNone(kernel.horizon(['0','1/10'],H,B,'1/10','CONTINUOUS_LENGTH_TAIL',PI,PERIOD)['minimum_integer_units'])
    def test_half_horizon_search(self):self.assertEqual(kernel.horizon(LIMIT,H,B,'1/5','HALF_INTEGER_LENGTH_SEQUENCE',PI,PERIOD),audit.searched_horizon(LIMIT,H,B,'1/5','HALF_INTEGER_LENGTH_SEQUENCE',PI,PERIOD))
    def test_tail_horizon_search(self):self.assertEqual(kernel.horizon(LIMIT,H,B,'1/5','CONTINUOUS_LENGTH_TAIL',PI,PERIOD),audit.searched_horizon(LIMIT,H,B,'1/5','CONTINUOUS_LENGTH_TAIL',PI,PERIOD))
    def test_closed_certifying_cutoff(self):
        h=kernel.horizon(LIMIT,H,B,'1/5','CONTINUOUS_LENGTH_TAIL',PI,PERIOD);self.assertTrue(h['real_cutoff_inclusive']);self.assertEqual(h['at_real_cutoff_status'],kernel.CERT)
    def test_open_refuting_cutoff(self):
        h=kernel.horizon(['1/5','1/4'],H,B,'1/10','CONTINUOUS_LENGTH_TAIL',PI,PERIOD);self.assertFalse(h['real_cutoff_inclusive']);self.assertEqual(h['at_real_cutoff_status'],kernel.OPEN)
    def test_analytic_phase_control(self):self.assertEqual(kernel.phase_controls([PI,PI]),audit.controls([PI,PI]))
    def test_phase_control_straddles(self):
        a,b=kernel.phase_controls([PI,PI]);self.assertLess(a['squared_RMS_interval'][1],Q(5,9));self.assertGreater(b['squared_RMS_interval'][0],Q(5,9))
    def test_moment_Cauchy(self):self.assertLessEqual((Q(1,2)+Q(2,3))**2,(Q(1,4)+Q(2,9))*3)
    def test_spectral_cross_multiplier(self):
        for k2 in [4,9,100]:self.assertLessEqual(Q(k2,k2-1),Q(4,3))
if __name__=='__main__':unittest.main()
