"""T2 authored affine boxes and T1 service-boundary polynomial controls."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import optimum_model as model
import optimum_audit as audit

SETTINGS={'relaxation_tolerance':'1/1048576','power_tolerance':'1/4294967296','resolution_gap':'1/10000','cover_node_cap':200000,'cover_depth_cap':80}
def parts(th=(Q(0),Q(1,10)),phi=Q(1,5)):
    return [(Q(1,4),Q(3,4),(Q(0),Q(-1,10)),th,(Q(0),Q(-1,10)),(Q(0),phi))]

class Boundaries(unittest.TestCase):
    def test_source_equality_is_not_excluded(self):
        okay,w,_=model.oracle(parts(),Q(1,2),Q(3,40),200000,80);self.assertFalse(okay);self.assertEqual(w['J'],Q(3,4))
    def test_above_capacity_is_excluded(self):self.assertTrue(model.oracle(parts(),Q(1,2),Q(1,10),200000,80)[0])
    def test_isolated_capacity_vertex_survives(self):
        okay,w,_=model.oracle(parts((Q(-1),Q(2,3)),Q(2)),Q(1,4),Q(1,9),200000,80);self.assertFalse(okay);self.assertEqual(w['J'],Q(1,3))
    def test_source_boundary_cannot_supply_strict_leaf(self):
        with self.assertRaises(AssertionError):audit.branch_check([Q(3,40),Q(-1,10),Q(0),Q(0)],Q(1,4),Q(3,4),True,Counter())
    def test_closed_ideal_equality_can_supply_leaf(self):audit.branch_check([Q(1,4),Q(-1),Q(1),Q(0)],Q(0)+Q(1,4),Q(3,4),False,Counter())
    def test_zero_ratio_is_outside_oracle_contract(self):
        with self.assertRaises(AssertionError):model.branches(parts()[0],Q(0),model.PI[0],Q(1,100))
    def test_unit_ratio_is_outside_oracle_contract(self):
        with self.assertRaises(AssertionError):model.branches(parts()[0],Q(1),model.PI[0],Q(1,100))
    def test_missing_cover_tail_is_refused(self):
        obj={'lower':'0','upper':'1/2','lower_dual':None,'bisections':1}
        with self.assertRaises(AssertionError):audit.cover_check(obj,parts(),Q(1,10),[[0,Q(1,4),Q(1,2),'SOURCE_SERVICE']],{'relaxation_tolerance':'1'},Counter())
    def test_negative_cover_branch_is_refused(self):
        with self.assertRaises(AssertionError):audit.branch_check([Q(-1),Q(0),Q(0),Q(0)],Q(1,4),Q(3,4),False,Counter())
    def test_nonnegative_source_polynomial_is_not_strict(self):
        self.assertFalse(model.positive_quadratic([Q(1,4),Q(-1),Q(1),Q(0)],Q(1,4),Q(3,4)))

def control(shape,L,sigma):
    def test(self):
        source=parts();parent={'enclosure':{'lower':'1/100','upper':str(model.service.universal(sigma,Q(3,4))['upper'])}}
        obj,leaves=model.query(source,shape,L,sigma,parent,SETTINGS);relaxed=obj['relaxation'];counts=Counter();audit.cover_check(relaxed,source,sigma,leaves,SETTINGS,counts)
        eta=audit.primal_check(obj['new_anchor'],source,shape,L,sigma,relaxed,SETTINGS,counts)
        self.assertGreaterEqual(obj['enclosure']['lower'],Q(parent['enclosure']['lower']));self.assertLessEqual(obj['enclosure']['upper'],Q(parent['enclosure']['upper']))
        self.assertEqual(eta,obj['new_anchor']['efficiency_witness']);self.assertEqual(obj['enclosure']['status'],'WITHIN_DECLARED_GAP')
    return test

for i,(shape,L,sigma) in enumerate((shape,L,sigma) for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ'] for L in [Q(1,2),Q(1)] for sigma in [Q(1,10000),Q(1,1000),Q(1,100),Q(1,20),Q(3,40)]):
    setattr(Boundaries,'test_complete_service_bound_'+str(i),control(shape,L,sigma))

if __name__=='__main__':unittest.main()
