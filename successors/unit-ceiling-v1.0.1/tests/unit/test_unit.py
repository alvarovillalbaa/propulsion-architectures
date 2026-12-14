"""T2 authored affine source boxes; no measured equipment or new source matrix."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import unit_model as model
import unit_audit as audit

def parts(tlo=Q(-1,10),thi=Q(1,10),plo=Q(-1,10),phi=Q(1,5)):
    return [(Q(1,4),Q(3,4),(Q(0),tlo),(Q(0),thi),(Q(0),plo),(Q(0),phi))]

class UnitFamily(unittest.TestCase):
    def test_positive_thrust_floor_refuses_zero_anchor(self):self.assertIsNone(model.parameters(parts(tlo=Q(1,100)),Q(1),Q(1,2)))
    def test_positive_power_floor_refuses_zero_anchor(self):self.assertIsNone(model.parameters(parts(plo=Q(1,100)),Q(1),Q(1,2)))
    def test_zero_thrust_margin_refused(self):self.assertIsNone(model.parameters(parts(thi=Q(0)),Q(1),Q(1,2)))
    def test_zero_power_margin_refused(self):self.assertIsNone(model.parameters(parts(phi=Q(0)),Q(1),Q(1,2)))
    def test_zero_slope_refused(self):self.assertIsNone(model.parameters(parts(),Q(0),Q(1,2)))
    def test_positive_source_margin_not_sufficient(self):
        source=[(Q(1),Q(2),(Q(1,5),Q(-1,5)),(Q(0),Q(1)),(Q(0),Q(-1)),(Q(0),Q(2)))]
        result=model.solve(source,Q(1,5),Q(1),[0]);self.assertEqual(result['status'],'UNIT_CEILING_UNRESOLVED');self.assertEqual(result['reason'],'ZERO_LIMIT_GATE_REFUSED')
    def test_unit_efficiency_violates_positive_thrust_gate(self):
        x,t=Q(1,2),Q(1,100);p=x*t
        poly=audit.old.old.coefficients((Q(0),t),(Q(0),p),audit.old.old.K[0],Q(0))
        self.assertLess(audit.old.old.eval_poly(poly,x),0)
    def test_zero_limit_is_not_strict_class(self):
        result=model.solve(parts(),Q(1),Q(1,2),[0,4]);self.assertFalse(result['zero_limit_in_strict_class']);self.assertFalse(result['supremum_attained'])
    def test_requested_gap_construction(self):
        x=Q(1,2);K,tmax=model.parameters(parts(),Q(1),x);delta=Q(1,10**20);t=min(tmax,delta*x*x/2)
        eta=x*t/model.power(x,K,t);self.assertGreater(eta,1-delta);self.assertLess(eta,1)
    def test_sequence_improves_while_service_vanishes(self):
        result=model.solve(parts(),Q(1),Q(1,2),[0,4,16,32,64]);s=result['sample_witnesses']
        self.assertTrue(all(a['anchor_eta']<b['anchor_eta']<1 and a['t']>b['t']>0 and a['p']>b['p']>0 for a,b in zip(s,s[1:])))

def check_case(x,L):
    def test(self):
        result=model.solve(parts(),L,x,[0,4,16]);self.assertEqual(result['status'],'UNIT_SUPREMUM_NOT_ATTAINED')
        K,tmax=result['K'],result['t_max'];self.assertEqual(K*x,1);self.assertLessEqual(tmax,L)
        counts=Counter();audit.support(parts(),L,x,Q(0),Q(0),False,counts)
        for sample in result['sample_witnesses']:
            cells,minimum=audit.support(parts(),L,x,sample['t'],sample['p'],True,counts)
            self.assertEqual(cells,sample['complete_cells']);self.assertEqual(minimum,sample['global_power_min'])
            self.assertGreater(sample['anchor_eta'],0);self.assertLess(sample['anchor_eta'],1)
    return test

for i,(x,L) in enumerate((x,L) for x in [Q(1,3),Q(2,5),Q(1,2),Q(3,5),Q(2,3)] for L in [Q(1,5),Q(1,2),Q(1),Q(2)]):
    setattr(UnitFamily,'test_authored_family_'+str(i),check_case(x,L))


class ClosedSign(unittest.TestCase):
    pass

for i,(poly,expected) in enumerate([
    ([Q(1,4),-1,1],True),([0,0,1,-1],True),([0,1,-2,1],True),
    ([Q(1,4),Q(-3,4),0,1],True),([Q(-1,4),Q(3,4),0,-1],False),
    ([0,-1,0,1],False),([Q(3,16),Q(-13,16),0,1],False),
    ([Q(1,4)+Q(1,2**160),-1,1],True),([Q(1,4)-Q(1,2**160),-1,1],False),([1,-1],True)]):
    def make(poly,expected):
        def test(self):
            import unit_sign
            self.assertEqual(unit_sign.nonnegative(poly,Q(0),Q(1)),expected)
        return test
    setattr(ClosedSign,'test_exact_contact_'+str(i),make(poly,expected))

if __name__=='__main__':unittest.main()
