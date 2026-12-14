"""Authored local-versus-global extension and minimum-power controls."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import anchor_model as m
import anchor_audit as a

def fixed(tlo='1/100',thi='1/5',pl='1/100',ph='1'):
    return [(Q(0),Q(1),(Q(0),Q(tlo)),(Q(0),Q(thi)),(Q(0),Q(pl)),(Q(0),Q(ph)))]

class Controls(unittest.TestCase):
    def test_local_point_no_global_extension(self):
        parts=fixed('1/10','1/10','0','1');x,t,p=Q(1,10),Q(1,10),Q(1,20)
        self.assertLess(m.ideal_upper(x,t),p)
        ok,w,_=m.evaluate(parts,'LIPSCHITZ',Q(0),x,t,p);self.assertFalse(ok)
        a.strict_fail(a.geometry(parts,'LIPSCHITZ',Q(0),x,t,p),w,x,p,Counter())

    def test_shape_changes_extension(self):
        parts=fixed('1/10','1/5','0','1');x,t,p=Q(1,10),Q(1,10),Q(1,20)
        self.assertTrue(m.evaluate(parts,'LIPSCHITZ',Q(1),x,t,p)[0]);self.assertFalse(m.evaluate(parts,'NONINCREASING_LIPSCHITZ',Q(1),x,t,p)[0])

    def test_zero_power_refused(self):
        ok,w,_=m.evaluate(fixed(pl='-1'),'LIPSCHITZ',Q(1),Q(1,2),Q(1,10),Q(0))
        self.assertFalse(ok);self.assertEqual(w['reason'],'NONPOSITIVE_ANCHOR_POWER')

    def test_anchor_values_and_source_shape(self):
        parts=fixed();c=a.geometry(parts,'NONINCREASING_LIPSCHITZ',Q(1,5),Q(1,3),Q(1,10),Q(1,5))
        a.source_constraints(c,'NONINCREASING_LIPSCHITZ',Q(1,5),Q(1,3),Q(1,10),Q(1,5),Counter())

    def test_source_lower_power_is_exact_minimum(self):
        seed={'kind':'CONTROL','J':Q(1,2),'t':Q(1,10),'p':Q(1,2),'balance':None}
        j=m.solve(fixed(pl='1/2'),'LIPSCHITZ',Q(1),seed,Q(1,2**32));self.assertEqual(j['minimum_p_lower'],Q(1,2));self.assertEqual(j['minimum_p_upper'],Q(1,2))

    def test_constant_minimum_power_closed_formula(self):
        seed={'kind':'CONTROL','J':Q(1,10),'t':Q(1,10),'p':Q(1,20),'balance':None}
        j=m.solve(fixed('1/10','1/10','0','1'),'LIPSCHITZ',Q(0),seed,Q(1,2**32))
        exact=.05*(1+(1+.8/3.141592653589793)**.5)
        self.assertLessEqual(float(j['minimum_p_lower']),exact+1e-16);self.assertGreaterEqual(float(j['minimum_p_upper']),exact-1e-16)

    def test_negative_signed_thrust_retained(self):
        c=m.curves(fixed('-1/10','1/5','0','1'),'LIPSCHITZ',Q(1),Q(1,2),Q(1,10),Q(1,2))
        self.assertTrue(any(T[0]*(l+h)/2+T[1]<0 for l,h,T,P,U in c))

    def test_balance_is_inside_source_interval(self):
        b=m.balance(fixed(),Q(1,2));self.assertGreater(b['t'],0);self.assertLessEqual(b['t'],Q(1,5))

    def test_false_obstruction_rejected(self):
        c=a.geometry(fixed(),'LIPSCHITZ',Q(1),Q(1,2),Q(1,10),Q(1,2))
        with self.assertRaises(AssertionError):a.strict_fail(c,{'cell':0,'J':'0','reason':'IDEAL_POWER_DEFICIT'},Q(1,2),Q(1,2),Counter())

    def test_primary_and_separate_geometry(self):
        parts=fixed();args=('LIPSCHITZ',Q(1,5),Q(1,3),Q(1,10),Q(1,5))
        left=m.curves(parts,*args);right=a.geometry(parts,*args)
        self.assertEqual([c[:4] for c in left],[c[:4] for c in right])

def case(shape,L,x):
    def test(self):
        parts=fixed();seed={'kind':'CONTROL','J':Q(x),'t':Q(1,10),'p':Q(1,4),'balance':None};j=m.solve(parts,shape,Q(L),seed,Q(1,2**32))
        curve=a.geometry(parts,shape,Q(L),Q(x),Q(1,10),j['minimum_p_upper']);a.source_constraints(curve,shape,Q(L),Q(x),Q(1,10),j['minimum_p_upper'],Counter());a.complete_pass(curve,Counter())
        if j['minimum_p_lower_dual']:a.strict_fail(a.geometry(parts,shape,Q(L),Q(x),Q(1,10),j['minimum_p_lower']),j['minimum_p_lower_dual'],Q(x),j['minimum_p_lower'],Counter())
        self.assertLessEqual(j['minimum_p_upper']-j['minimum_p_lower'],Q(1,2**32))
    return test

for i,(shape,L) in enumerate([('LIPSCHITZ','0'),('LIPSCHITZ','1/5'),('NONINCREASING_LIPSCHITZ','0'),('NONINCREASING_LIPSCHITZ','1/5')]):
    for j,x in enumerate(['1/10','1/4','1/2','3/4','9/10']):setattr(Controls,'test_analytic_'+str(i)+'_'+str(j),case(shape,L,x))

if __name__=='__main__':unittest.main()
