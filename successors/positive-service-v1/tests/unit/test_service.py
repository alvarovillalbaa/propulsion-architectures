"""T2 synthetic affine boxes and T1 exact-capacity/ideal-bound controls."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import service_model as model
import service_audit as audit

def parts(th=(Q(0),Q(1,10)),tl=(Q(0),Q(-1,10))):
    return [(Q(1,4),Q(3,4),tl,th,(Q(0),Q(-1,10)),(Q(0),Q(1,5)))]

class Service(unittest.TestCase):
    def test_interior_capacity(self):self.assertEqual(model.maximum(parts((Q(-1),Q(1)))),(Q(1,4),Q(1,2)))
    def test_equal_endpoint_tie(self):self.assertEqual(model.maximum(parts((Q(1),Q(-1)))),(Q(-3,16),Q(1,4)))
    def test_constant_thrust_capacity(self):self.assertEqual(model.maximum(parts()),(Q(3,40),Q(3,4)))
    def test_strict_subunit_cap(self):
        b=model.universal(Q(1,1000),Q(3,4));self.assertTrue(0<b['lower']<=b['upper']<1)
    def test_higher_floor_lowers_universal_cap(self):self.assertLess(model.universal(Q(1,100),Q(3,4))['upper'],model.universal(Q(1,1000),Q(3,4))['lower'])
    def test_larger_support_weakens_universal_cap(self):self.assertGreater(model.universal(Q(1,1000),Q(1))['lower'],model.universal(Q(1,1000),Q(1,2))['upper'])
    def test_capacity_bound_refuses_forgery(self):
        cap=model.capacity(parts(),'LIPSCHITZ',Q(1));cap['maximum_service']=Q(1,100)
        with self.assertRaises(AssertionError):audit.verify_capacity(cap,parts(),'LIPSCHITZ',Q(1),Counter())
    def test_universal_cap_refuses_unit(self):
        cap=model.universal(Q(1,100),Q(3,4));cap['upper']=Q(1)
        with self.assertRaises(AssertionError):audit.verify_universal(cap,Q(1,100),Q(3,4),Counter())
    def test_positive_source_floor_can_exceed_requested_service(self):
        j=model.solve(parts(tl=(Q(0),Q(1,50))),'LIPSCHITZ',Q(1),Q(3,4),Q(1,1000),Q(1,2**24));self.assertGreater(j['service'],Q(1,1000))
    def test_equality_capacity_is_attainable(self):
        cap=model.capacity(parts(),'NONINCREASING_LIPSCHITZ',Q(1));j=model.solve(parts(),'NONINCREASING_LIPSCHITZ',Q(1),cap['J'],cap['maximum_service'],Q(1,2**24));self.assertEqual(j['service'],cap['maximum_service'])

def control(shape,L,sigma):
    def test(self):
        source=parts();cap=model.capacity(source,shape,L);audit.verify_capacity(cap,source,shape,L,Counter())
        j=model.solve(source,shape,L,cap['J'],sigma,Q(1,2**24));curve,minimum=audit.support(source,shape,L,j['J'],j['CT'],j['minimum_p_upper'],Counter())
        self.assertEqual(len(curve),j['complete_cells']);self.assertEqual(minimum,j['global_power_min']);self.assertGreaterEqual(j['service'],sigma)
        if j['lower_dual']:audit.old.strict_fail(audit.old.geometry(source,shape,L,j['J'],j['CT'],j['minimum_p_lower']),j['lower_dual'],j['J'],j['minimum_p_lower'],Counter())
        b=model.universal(sigma,source[-1][1]);audit.verify_universal(b,sigma,source[-1][1],Counter());self.assertLessEqual(j['efficiency_witness'],b['upper'])
    return test

for i,(shape,L,sigma) in enumerate((shape,L,sigma) for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ'] for L in [Q(1,2),Q(1)] for sigma in [Q(1,10000),Q(1,1000),Q(1,100),Q(1,20),Q(3,40)]):
    setattr(Service,'test_positive_floor_'+str(i),control(shape,L,sigma))

if __name__=='__main__':unittest.main()
