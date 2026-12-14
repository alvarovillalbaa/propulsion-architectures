"""Analytic ceilings,branch counterexamples and complete-curve controls."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import coupled_model as m
import coupled_audit as a
import coupled_records as record

def fixed(tlo,thi,pl,ph):return [(Q(1,10),Q(1),(Q(0),Q(tlo)),(Q(0),Q(thi)),(Q(0),Q(pl)),(Q(0),Q(ph)))]

class Controls(unittest.TestCase):
    def test_zero_thrust_zero_peak(self):
        parts=fixed('-1','0','1','2');r=m.relaxation(parts,Q(1,2**20))
        self.assertEqual(r['upper'],0);a.relaxation_check(record.pack(r),parts,Q(1,2**20),Counter())

    def test_unit_supremum_is_not_curve(self):
        parts=fixed('-1','1','-1','2');r=m.relaxation(parts,Q(1,2**20))
        self.assertEqual(r['upper'],1);self.assertGreater(r['lower'],Q(999,1000))
        a.relaxation_check(record.pack(r),parts,Q(1,2**20),Counter())

    def test_nondyadic_quadratic_touch(self):
        a.branch_check([Q(1,9),Q(-2,3),Q(1),Q(0)],Q(0),Q(1),Counter())

    def test_interior_negative_rejected(self):
        with self.assertRaises(AssertionError):a.branch_check([Q(1,16),Q(-1),Q(1),Q(0)],Q(0),Q(1),Counter())

    def test_concave_cubic_endpoint_minimum(self):
        a.branch_check([Q(1),Q(1),Q(0),Q(-1)],Q(0),Q(1),Counter())

    def test_wrong_cubic_curvature_refused(self):
        with self.assertRaises(AssertionError):a.branch_check([Q(1),Q(0),Q(0),Q(1)],Q(0),Q(1),Counter())

    def test_primal_strict_power_floor(self):
        parts=fixed('-1','0','-1','1');p=m.primal(parts,Q(0),Q(1,2**20))
        self.assertGreater(p['beta'],Q(1,2));a.primal_check(record.pack(p),parts,Q(0),Counter())

    def test_missing_cover_refused(self):
        parts=fixed('1/10','1/5','1','2');r=record.pack(m.relaxation(parts,Q(1,2**20)));r['partition']=[]
        with self.assertRaises(AssertionError):a.relaxation_check(r,parts,Q(1,2**20),Counter())

    def test_false_local_dual_refused(self):
        parts=fixed('1/10','1/5','1','2');r=record.pack(m.relaxation(parts,Q(1,2**20)));r['lower_dual']['J']='0'
        with self.assertRaises(AssertionError):a.relaxation_check(r,parts,Q(1,2**20),Counter())

    def test_relaxation_bounds_analytic_constant_power(self):
        parts=fixed('1/10','1/5','1','2');r=m.relaxation(parts,Q(1,2**20))
        self.assertLessEqual(r['lower'],Q(1,5));self.assertGreaterEqual(r['upper'],Q(1,5))

def authored_case(tlo,thi,pl,ph,alpha):
    def test(self):
        parts=fixed(tlo,thi,pl,ph);r=m.relaxation(parts,Q(1,2**20));p=m.primal(parts,Q(alpha),Q(1,2**20))
        a.relaxation_check(record.pack(r),parts,Q(1,2**20),Counter());eta=a.primal_check(record.pack(p),parts,Q(alpha),Counter())
        self.assertLessEqual(eta,r['upper']);self.assertGreaterEqual(eta,0)
    return test

cases=[('1/100','1/10','0','1'),('1/100','1/10','1/100','1'),('1/10','1/5','1/10','1'),('-1/10','1/10','-1/10','1')]
for i,c in enumerate(cases):
    for j,alpha in enumerate(['0','1/4','1/2','3/4','1']):setattr(Controls,'test_complete_case_'+str(i)+'_'+str(j),authored_case(*c,alpha))

if __name__=='__main__':unittest.main()
