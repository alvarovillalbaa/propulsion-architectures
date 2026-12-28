"""Independent controls for strict duty, exact arithmetic and material damping."""

from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from audit import check_witness, matrix_controls
from kernel import select_time, spectral_floor, witness


class WindowWitnesses(unittest.TestCase):
    def test_duty_arbitrarily_close_to_half_has_adaptive_witness(self):
        duty = Q(1,2)+Q(1,2**32)
        theta = (2*duty-1)/(4*duty)
        for d,h,ell in [(Q(1,10**7),Q(1,50),Q(9)),(Q(50),Q(100),Q(1)),(Q(10),Q(1,100),Q(15))]:
            item = witness(d,h,ell,theta,duty)
            rate,_ = check_witness(item,d,h,ell,theta,duty)
            self.assertGreater(rate,0)

    def test_half_duty_bound_does_not_emit_a_time(self):
        damping,upper,ell = Q(1,2),Q(2),Q(1)
        w = witness(damping,upper,ell,Q(1,4),Q(1,2))
        scenario = {'duty':'1/2','witnesses':{'mix_1/4':w}}
        self.assertEqual(select_time(scenario,10,Q(1,4)),{'duty':'1/2','status':'BOUND_INCONCLUSIVE'})

    def test_exact_spectral_floor_and_noncommuting_forms(self):
        ell = spectral_floor(Q(2),64)
        self.assertLessEqual(ell**2,2)
        self.assertGreater((ell+Q(1,2**64))**2,2)
        self.assertEqual(matrix_controls(),405)

    def test_independent_audit_refuses_too_large_active_rate(self):
        inputs = Q(2),Q(1,2),Q(5),Q(1,8),Q(3,4)
        wrong = witness(*inputs)
        wrong['active_rate_s_minus1'] += 1
        with self.assertRaisesRegex(ValueError,'coherent window'):
            check_witness(wrong,*inputs)


if __name__=='__main__':
    unittest.main()
