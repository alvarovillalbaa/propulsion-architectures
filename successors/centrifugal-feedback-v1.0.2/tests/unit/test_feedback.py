"""Distinct rods and exact energy/index identities,not registered blade cases."""
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import feedback as f
import control as c
import bounds as b
from upstream import I,PI,axial_reference as ar

class TestFeedback(unittest.TestCase):
    P=(.03,.1,13,.001,.02,.2,.4)
    @classmethod
    def setUpClass(cls):
        cls.small=f.solve(*cls.P,64,80,1e-14)
        cls.large=f.solve(*cls.P,128,80,1e-14)
        cls.shot=c.shoot(*cls.P,256)
    def field(self,row):return f.Field(row['extension_profile'],row['pitch_profile'],*self.P[:6])
    def test_01_rod_zero(self):self.assertEqual(c.rod(0,.2,.7),(0,0))
    def test_02_rod_root(self):self.assertAlmostEqual(c.rod(.03,.2,0)[0],0,15)
    def test_03_rod_tip_traction(self):self.assertAlmostEqual(c.rod(.03,.2,1)[1],0,15)
    def test_04_rod_feedback_increases_root_tension(self):self.assertGreater(c.rod(.03,.2,0)[1],.03*(.2+.5))
    def test_05_rod_ODE(self):
        h=1e-5;s=.37;w,n=c.rod(.03,.2,s)
        dn=(c.rod(.03,.2,s+h)[1]-c.rod(.03,.2,s-h)[1])/(2*h)
        self.assertAlmostEqual(dn,-.03*(.2+s+w),10)
    def test_06_rod_closed_form_interval(self):
        p={'kappa':I(F(3,100)),'root':F(1,5)};a=b.analytic_rod(p);w,n=c.rod(.03,.2,1)
        self.assertLess(abs(float(a['tip_extension_over_L_interval'][0])-w),1e-14)
    def test_07_shooting_terminal(self):self.assertLess(max(abs(self.shot[-1][1]),abs(self.shot[-1][3])),1e-12)
    def test_08_fixed_point_vs_shooting_extension(self):self.assertLess(max(abs(float(v)-self.shot[2*j][0]) for j,v in enumerate(self.large['extension_profile'])),2e-7)
    def test_09_fixed_point_vs_shooting_pitch(self):self.assertLess(max(abs(float(v)-self.shot[2*j][2]) for j,v in enumerate(self.large['pitch_profile'])),2e-7)
    def test_10_refinement_reduces_pitch_difference(self):
        small=max(abs(float(v)-self.shot[4*j][2]) for j,v in enumerate(self.small['pitch_profile']))
        large=max(abs(float(v)-self.shot[2*j][2]) for j,v in enumerate(self.large['pitch_profile']))
        self.assertLess(large,small*.4)
    def test_11_constitutive_inverse(self):
        q=c.inverse(1.2,.2,-.08);self.assertLess(abs(1.2*q+.2*q**3+.08),1e-16)
    def test_12_exact_hessian(self):
        e,q=F(1,50),F(1,10);v,t=F(3,100),F(1,25);step=F(1,100)
        def energy(z):
            a=e+2*z*v;r=q+z*t
            return F(3,4)*a*a+3*a*r*r+F(15,4)*r**4+r*r/2
        actual=(-energy(2*step)+16*energy(step)-30*energy(0)+16*energy(-step)-energy(-2*step))/(12*step*step)
        n=e+2*q*q;h=2*q;k=1+6*n+9*q*q
        self.assertEqual(actual,6*(v+h*t)**2+k*t*t)
    def test_13_spin_tangent_sign(self):
        field=self.field(self.large);K=f.matrix(field,4,256);T,_=f.ad.assemble(f.coefficients(field),4,256)
        self.assertAlmostEqual(T[0][0]-K[0][0],13*.03,13)
    def test_14_independent_matrix(self):
        field=self.field(self.large);K=f.matrix(field,4,256);ref=c.GaussField(self.large['extension_profile'],self.large['pitch_profile'],*self.P[:6],False);Q=c.matrix(ref,4,256)
        self.assertLess(max(abs(x-y)/max(1,abs(y)) for a,z in zip(K,Q) for x,y in zip(a,z)),1e-7)
    def test_15_exact_inertia(self):self.assertEqual(ar.inertia([[2,0],[0,5]],3,[1,1]),1)
    def test_16_indexed_root(self):self.assertEqual(ar.enclose([[2,0],[0,5]],'2',0,[1,1],'1e-8')['inertia_at_endpoints'],[0,1])
    def test_17_zero_minor_refused(self):
        with self.assertRaises(ValueError):ar.inertia([[2,0],[0,5]],2,[1,1])
    def test_18_asymmetry_refused(self):
        with self.assertRaises(ValueError):ar.inertia([[2,1],[0,5]],0,[1,1])
    def test_19_residual_error_majorant(self):
        L=list(map(I,[F(1,10),F(1,20),F(1,30),F(1,5)]));ew,et=b.error_from_residual(L,I(F(1,1000)),I(F(1,2000)))
        self.assertGreaterEqual(ew,F(1,10)*ew+F(1,20)*et+F(1,1000)-F('1e-55'))
        self.assertGreaterEqual(et,F(1,30)*ew+F(1,5)*et+F(1,2000)-F('1e-55'))
    def test_20_physical_units(self):
        E,rho,L,Ip,A,GJ,omega=map(F,[21,3,2,4,1,6,5]);chi=E*Ip/GJ;kappa=rho*omega**2*L**2/E;scale=GJ/(rho*Ip*L**2)
        self.assertEqual(chi*kappa*scale,omega**2)
    def test_21_continuous_residual_covers_distinct_shooting_fixture(self):
        p={k:I(F(v)) for k,v in [('kappa','0.03'),('eta','0.1'),('chi','13'),('cubic','0.02'),('beta','0.4')]};p.update(d=F(1,1000),root=F(1,5))
        field=b.Field(p,F(1,4),self.large['extension_profile'],self.large['pitch_profile']);proof=field.equilibrium(512)
        for values,column,label in [(self.large['extension_profile'],0,'uniform_extension_error_upper'),(self.large['pitch_profile'],2,'uniform_pitch_error_upper_rad')]:
            self.assertLess(max(abs(float(v)-self.shot[2*j][column]) for j,v in enumerate(values)),float(F(proof[label])))
    def test_22_constant_angle_analytic_rod_inside_continuous_bound(self):
        row=f.solve(.03,0,13,.001,.02,.2,0,64,80,1e-14,True)
        p={k:I(F(v)) for k,v in [('kappa','0.03'),('eta','0'),('chi','13'),('cubic','0.02'),('beta','0')]};p.update(d=F(1,1000),root=F(1,5),scale=I(1))
        field=b.Field(p,0,row['extension_profile'],row['pitch_profile']);proof=field.equilibrium(256);out=field.consequences(proof,'0.1');analytic=b.analytic_rod(p)
        for k in ['tip_extension_over_L_interval','root_mean_fiber_strain_interval']:
            self.assertLessEqual(F(out[k][0]),F(analytic[k][0]));self.assertGreaterEqual(F(out[k][1]),F(analytic[k][1]))
    def test_23_highest_nested_space_quadrature(self):
        field=self.field(self.large);K=f.matrix(field,12,2048)
        ref=c.GaussField(self.large['extension_profile'],self.large['pitch_profile'],*self.P[:6],False);Q=c.matrix(ref,12,512)
        self.assertLess(max(abs(x-y)/max(1,abs(y)) for a,z in zip(K,Q) for x,y in zip(a,z)),1e-7)
    def test_24_zero_spin_root_under_changed_quadrature(self):
        row=f.solve(0,0,13,.001,.02,.2,.4,64,80,1e-14,True)
        field=f.Field(row['extension_profile'],row['pitch_profile'],0,0,13,.001,.02,.2,True)
        for cells in [512,2048]:
            K=f.matrix(field,12,cells);point=f.ad.jacobi(K)[0][0]
            cert=ar.enclose(K,f.text(point),0,[1]*24,'1e-8');analytic=PI.square()/4
            self.assertLessEqual(F(cert['lambda_interval_exact'][0]),F(analytic.lo))
            self.assertGreaterEqual(F(cert['lambda_interval_exact'][1]),F(analytic.hi))

if __name__=='__main__':unittest.main()

