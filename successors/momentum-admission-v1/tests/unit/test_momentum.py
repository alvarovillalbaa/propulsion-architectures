"""Authored analytic and adversarial controls,before the complete source matrix."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import momentum_model as m
import momentum_audit as audit
import momentum_records as record

class Controls(unittest.TestCase):
    def test_pi_independent_bounds(self):
        self.assertEqual(m.K,audit.K);self.assertLess(m.K[1]-m.K[0],Q(1,2**120))

    def test_quadratic_gate_negative_branch(self):
        parts=[(Q(0),Q(1),(Q(0),Q(0)),(Q(0),Q(-1)),(Q(0),Q(1)))]
        self.assertFalse(m.oracle(parts,Q(0))[0]);self.assertTrue(m.oracle(parts,Q(1))[0])

    def test_interior_deficit_with_positive_endpoints(self):
        c=[Q(3,16),Q(-1),Q(1),Q(0)]
        self.assertGreater(m.value(c,Q(0)),0);self.assertGreater(m.value(c,Q(1)),0)
        self.assertEqual(list(m.critical(c,Q(0),Q(1))),[(Q(1,2),Q(1,2))])
        with self.assertRaises(ValueError):audit.certify(c,Q(0),Q(1),Counter())

    def test_closed_zero_touch(self):
        audit.certify([Q(1,4),Q(-1),Q(1),Q(0)],Q(0),Q(1),Counter())

    def test_cubic_two_stationary_roots(self):
        roots=list(m.critical([Q(0),Q(2),Q(-3),Q(1)],Q(0),Q(2)))
        self.assertEqual(len(roots),2)
        for l,h in roots:self.assertLessEqual(h-l,Q(1,2**120))

    def test_derivative_no_real_root(self):
        self.assertEqual(list(m.critical([Q(0),Q(1),Q(0),Q(1)],Q(0),Q(1))),[])

    def test_thrust_zero_split(self):
        pool={'T_lo':[['0','1','1','-1/2','s']], 'P_hi':[['0','1','0','1','s']]}
        a=m.cells(pool,Q(0),'T_lo','P_hi');b=audit.domains(pool,Q(0),'T_lo','P_hi')
        self.assertEqual(a,b);self.assertEqual([x[0] for x in a],[Q(0),Q(1,2)]);self.assertEqual(a[0][2],(0,0))

    def test_bernstein_positive_cubic(self):
        counts=Counter();audit.certify([Q(1),Q(-1),Q(1),Q(1)],Q(0),Q(1),counts)
        self.assertGreater(counts['Bernstein_nodes'],0)

    def test_slack_exact_interior_knots(self):
        parts=[(Q(0),Q(1,2),(Q(0),Q(0)),(Q(0),Q(0)),(Q(-1),Q(1))),
               (Q(1,2),Q(1),(Q(0),Q(0)),(Q(0),Q(0)),(Q(1),Q(0)))]
        self.assertEqual(m.solve(parts,Q(1,2**40))['source_upper_slack'],Q(1,2))

    def test_uniform_shift_matches_closed_form(self):
        # Constant positive thrust and power; F increases with J,so right endpoint is exact maximizer.
        parts=[(Q(0),Q(1),(Q(0),Q(1,10)),(Q(0),Q(1,20)),(Q(0),Q(1)))]
        job=m.solve(parts,Q(1,2**40));lo,hi=job['delta_lower'],job['delta_upper']
        expected=.05*(1+(1+.8/3.141592653589793)**.5)-.05
        self.assertLessEqual(float(lo),expected+1e-16);self.assertGreaterEqual(float(hi),expected-1e-16)
        audit.verify_job(record.pack(job),parts,Q(1,2**40),Counter())

def make_case(t,p,u,pass_gate,repair):
    def test(self):
        parts=[(Q(0),Q(1),(Q(0),Q(t)),(Q(0),Q(p)),(Q(0),Q(u)))]
        job=m.solve(parts,Q(1,2**40))
        self.assertEqual(job['base_gate'],'PASS' if pass_gate else 'VIOLATION');self.assertEqual(job['repair'],repair)
        audit.verify_job(record.pack(job),parts,Q(1,2**40),Counter())
    return test

cases=[('0','0','0',True),('0','1','1',True),('0','-1','1',False),('0','-1/2','0',False),
       ('0','-1/4','-1/8',False),('1/10','1','1',True),('1/10','1/2','1',True),('1/10','0','1',False),
       ('1/10','1/100','1/50',False),('1/10','-1/100','1',False),('1/2','2','2',True),('1/2','1','2',True),
       ('1/2','0','2',False),('1/2','1/10','1/5',False),('1','4','4',True),('1','2','4',True),
       ('1','0','4',False),('1','1/10','1/5',False),('2','8','8',True),('2','0','8',False)]
for i,(t,p,u,okay) in enumerate(cases):
    fixed_fail=i in [4,8,13,17]
    status='NO_CONSTANT_REPAIR_WITHIN_SOURCE_BOUNDS' if fixed_fail else 'ADMITTED_CONSTANT_REPAIR'
    setattr(Controls,'test_analytic_corner_'+str(i).zfill(2),make_case(t,p,u,okay,status))

if __name__=='__main__':unittest.main()
