"""Exact spectral identities and distinct constant/manufactured vector rods."""
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import spectrum as s
import control
from upstream import I,PI,trig_box

class Constant:
    chi=I(13);gamma=I(F(1,50))
    def state(self,x):return I(F(3,100)),I(0),I(F(4117,10000)),I(0),I(F(7,100))
    def bounds(self):return {'H':[I(F(3,100)),I(0),I(0)],'C':[I(F(4117,10000)),I(0),I(0)],'V':[I(F(7,100)),I(0),I(0)],'first_lower':F(2),'second_lower':F(15)}
    def analytic(self):
        k=PI.square()/4;a=13*k-self.gamma;b=13*F(3,100)*k;d=I(F(14117,10000))*k+F(7,100)
        return (a+d-((a-d).square()+4*b.square()).sqrt())/2
class PointConstant:
    chi=13.0;gamma=.02
    def state(self,x):return .03,1.4,.07

class Manufactured:
    chi=I(13);gamma=I(0)
    def state(self,x):
        co=trig_box(PI*x,True);sn=trig_box(PI*x);e=F(1,50)
        return I(0),I(0),e*(1+co),-e*PI*sn,-3*e*PI.square()*co/4
    def bounds(self):
        e=F(1,50);base=PI.square()/4
        return {'H':[I(0)]*3,'C':[I(2*e),e*PI,e*PI.square()],'V':[3*e*base,3*e*base*PI,3*e*base*PI.square()],'first_lower':F(2),'second_lower':F(15)}

class TestSpectrum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        field=Constant();lam=float(field.analytic().lo);k=(math.pi/2)**2;axial=-13*.03*k/(13*k-.02-lam)
        cls.trial=([format(axial,'.17g')],['1']);cls.small=s.enclose(field,*cls.trial,format(lam,'.17g'),64);cls.large=s.enclose(field,*cls.trial,format(lam,'.17g'),128)
    def test_01_two_level_Temple_exact(self):self.assertLessEqual(F(s.temple(I(F(5,2)),F(9,4),F(7),F(0))[0]),2)
    def test_02_rayleigh_is_upper(self):self.assertEqual(F(s.temple(I(F(5,2)),F(9,4),F(7),F(0))[1]),F(5,2))
    def test_03_gap_refused(self):
        with self.assertRaises(ValueError):s.temple(I(7),F(1),F(7),F(1))
    def test_04_zero_trial_refused(self):
        with self.assertRaises(ValueError):s.enclose(Constant(),['0'],['0'],'1',16)
    def test_05_unpaired_trial_refused(self):
        with self.assertRaises(ValueError):s.enclose(Constant(),['1','0'],['1'],'1',16)
    def test_06_constant_analytic_inclusion(self):
        truth=Constant().analytic();lo,hi=map(F,self.large['lambda_interval']);self.assertLessEqual(lo,F(truth.lo));self.assertGreaterEqual(hi,F(truth.hi))
    def test_07_refinement_contracts_constant_width(self):
        width=lambda p:F(p['lambda_interval'][1])-F(p['lambda_interval'][0]);self.assertLess(width(self.large),width(self.small)/3)
    def test_08_trial_norm_exact(self):self.assertEqual(F(self.large['trial_norm_exact']),sum(F(v)**2 for group in self.trial for v in group)/2)
    def test_09_odd_sine_basis(self):
        values=s.basis(3,16,12);x=7/32
        self.assertTrue(all(abs(float(sn.lo)-math.sin((2*j+1)*math.pi*x/2))<1e-13 for j,(sn,cs,k) in enumerate(values)))
    def test_10_odd_cosine_basis(self):
        values=s.basis(3,16,12);x=7/32
        self.assertTrue(all(abs(float(cs.lo)-math.cos((2*j+1)*math.pi*x/2))<1e-13 for j,(sn,cs,k) in enumerate(values)))
    def test_11_trial_second_derivative(self):
        values=s.basis(3,16,1);a=s.trial([F(3,5)],values);self.assertLess((a[2]+PI.square()*a[0]/4).absmax(),F('1e-50'))
    def test_12_constant_flux_shooting(self):
        lam=float(Constant().analytic().lo);out=control.root(PointConstant(),512,lam);self.assertLess(abs(float(out['lambda_numerical'])-lam),1e-8)
    def test_13_manufactured_variable_eigenfunction(self):
        truth=PI.square()*F(53,200);out=s.enclose(Manufactured(),['0'],['1'],str((F(truth.lo)+F(truth.hi))/2),128);lo,hi=map(F,out['lambda_interval']);self.assertLessEqual(lo,F(truth.lo));self.assertGreaterEqual(hi,F(truth.hi))
    def test_14_anchor_is_not_an_eigenvalue_claim(self):
        out=s.enclose(Constant(),*self.trial,'3',64);truth=Constant().analytic();self.assertLessEqual(F(out['lambda_interval'][0]),F(truth.lo));self.assertGreaterEqual(F(out['lambda_interval'][1]),F(truth.hi))
    def test_15_residual_bounds_nonnegative(self):self.assertGreaterEqual(F(self.large['anchor_residual_norm_squared_upper']),0)
    def test_16_coercivity_intersection(self):self.assertGreaterEqual(F(self.large['lambda_interval'][0]),2)
    def test_17_zero_spin_continuum_identity(self):
        out=s.zero_spin({'kappa':I(0),'eta':I(0),'chi':I(13)},512)
        self.assertEqual(out['lambda_interval'],(PI.square()/4).dump());self.assertEqual(out['anchor_residual_norm_squared_upper'],'0')
    def test_18_zero_spin_axial_gap_refused(self):
        with self.assertRaises(ValueError):s.zero_spin({'kappa':I(0),'eta':I(0),'chi':I(F(1,2))},512)

if __name__=='__main__':unittest.main()

