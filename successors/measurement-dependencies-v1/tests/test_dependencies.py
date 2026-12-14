"""Small dependency/cancellation/domain controls,not empirical uncertainty tests."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kernel
import audit


class DependencyTests(unittest.TestCase):
    def factors(self,**changes):return {v:(F(changes.get(v,1)),)*2 for v in ['V','T','Q','n','rho','D']}
    def value(self,k,**changes):return kernel.monomial(self.factors(**changes),kernel.EXPONENTS[k])[0]
    def test_nominal(self):self.assertEqual(self.value('eta'),1)
    def test_density_cancellation(self):self.assertEqual(self.value('eta',rho=2),1)
    def test_diameter_cancellation(self):self.assertEqual(self.value('eta',D=2),1)
    def test_rotation_efficiency(self):self.assertEqual(self.value('eta',n=2),F(1,2))
    def test_rotation_CT(self):self.assertEqual(self.value('CT',n=2),F(1,4))
    def test_derived_power_CP(self):self.assertEqual(self.value('CP',n=2),F(1,4))
    def test_diameter_CT(self):self.assertEqual(self.value('CT',D=2),F(1,16))
    def test_diameter_CP(self):self.assertEqual(self.value('CP',D=2),F(1,32))
    def test_velocity_factor(self):self.assertEqual(self.value('eta',V=2),2)
    def test_torque_factor(self):self.assertEqual(self.value('eta',Q=2),F(1,2))
    def test_thrust_factor(self):self.assertEqual(self.value('eta',T=2),2)
    def test_zero_center(self):self.assertEqual(kernel.scaled(F(0),[F(1,2),F(2)]),[0,0])
    def test_negative_center_order(self):self.assertEqual(kernel.scaled(F(-1),[F(1,2),F(2)]),[-2,F(-1,2)])
    def test_factor_domain(self):
        with self.assertRaises(ValueError):kernel.monomial({'n':(F(0),F(1))},{'n':-1})
    def test_direct_corner_definitions(self):
        f={'V':F(2),'T':F(3),'Q':F(4),'n':F(5),'rho':F(6),'D':F(7)}
        a=audit.definitions(f)
        self.assertEqual(a,{k:kernel.monomial({v:(x,x) for v,x in f.items()},p)[0] for k,p in kernel.EXPONENTS.items()})
    def test_joint_bounds(self):
        p={'reduced_variables':['V','T','Q','n','rho','D'],'authored_relative_halfwidths':{'all':'1/100'}}
        c=kernel.factor_boxes(p)[0];a,n=audit.corners(p,'all','1/100')
        self.assertEqual(__import__('record').pack(c),__import__('record').pack(a));self.assertEqual(n,64)
    def test_only_two_single_input_corners(self):
        p={'reduced_variables':['V','T','Q','n','rho','D']}
        a,n=audit.corners(p,'single_rho','1/100');self.assertEqual(n,2);self.assertEqual(a['ratio_bounds']['eta'],[1,1])
    def test_relaxation_is_strict_on_density(self):
        p={'reduced_variables':['V','T','Q','n','rho','D'],'authored_relative_halfwidths':{'single_rho':'1/100'}}
        self.assertGreater(kernel.factor_boxes(p)[0]['extra_normalized_width'],0)
    def test_root_square(self):self.assertEqual(kernel.root(F(4)),(2,2))
    def test_root_non_square(self):
        a,b=kernel.root(F(2));self.assertTrue(a*a<=2<=b*b)
    def test_separate_root(self):
        a,b=kernel.root(F(99,100));c,d=audit.certified_root(F(99,100));self.assertTrue(a<=c<=d<=b)
    def test_proxy_density_chain(self):
        p=kernel.pitot_proxy()[2];a,b=map(F,p['eta0_factor_bounds']);self.assertTrue(a<1<b)
    def test_fixed_power_counterfactual_differs(self):
        p=kernel.point_controls()[0];self.assertEqual(p['ratios']['eta'],F(100,101));self.assertEqual(p['fixed_power_counterfactual_eta_ratio'],1)
    def test_HTML_nested_label(self):
        p=kernel.Links();p.feed('<a href="data/x.txt"><b>1234</b></a>');self.assertEqual(p.links,[('data/x.txt','1234')])


if __name__=='__main__':unittest.main()
