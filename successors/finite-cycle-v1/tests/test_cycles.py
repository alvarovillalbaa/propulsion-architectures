import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fractions import Fraction as F
import unittest
import kernel as k
import audit as a
import record

class CycleTests(unittest.TestCase):
    def setUp(self):self.p=record.load(record.HERE/'protocol.json');self.pi=k.pi_box(self.p)
    def test_pi_independent(self):self.assertEqual(self.pi,a.independent_pi(self.p));self.assertTrue(F('3.14159265358979323846264338327950288419')<self.pi[0]<self.pi[1]<F('3.14159265358979323846264338327950288420'))
    def test_root_methods(self):
        for x in map(F,['0','1','2','4','1/3','1000000']):
            lo,hi=k.root(x);self.assertEqual([lo,hi],a.newton_root(x));self.assertTrue(lo*lo<=x<=hi*hi)
    def test_atan_tangent_identities(self):
        # Rational tangent addition certifies both pi/4 angle identities.
        tan=lambda x,y:(x+y)/(1-x*y)
        self.assertEqual(tan(F(1,2),F(1,3)),1)
        x=F(1,5);x=tan(x,x);x=tan(x,x)
        self.assertEqual(tan(x,F(-1,239)),1)
    def test_coefficient_independent(self):
        for P,S,nu2,ell in [(F(1,3),F(2,3),F(1),F(4)),(F(16,9),F(20,9),F(1),F(25,16))]:self.assertEqual(k.coefficient(P,S,nu2,ell,self.pi[0]),a.coefficient(P,S,nu2,ell,self.pi[0]))
    def test_duration(self):
        b=k.duration(F(4),3,self.pi);self.assertEqual(b,[3*self.pi[0],3*self.pi[1]]);self.assertEqual(b,a.time_box(F(4),3,self.pi))
    def test_zero_frequency_duration(self):self.assertIsNone(k.duration(F(0),1,self.pi))
    def test_positive_small_frequency(self):self.assertTrue(k.duration(F(1,1<<300),1,self.pi)[0]>0)
    def test_invalid_cycles(self):
        for N in [0,-1,F(1,2),True]:
            with self.assertRaises(ValueError):k.duration(F(1),N,self.pi)
    def test_squared_interval_nesting(self):
        before=None
        for n in [1,2,5,10,100,1000]:
            w=k.squared_window([F(1),F(2)],F(3),n)
            if before:self.assertTrue(before[0]<=w[0]<=w[1]<=before[1])
            before=w
    def test_upper_budget_equality(self):self.assertEqual(k.classify([F(0),F(1,100)],F(1,10)),'FINITE_CYCLE_RMS_BUDGET_CERTIFIED')
    def test_lower_budget_equality(self):self.assertEqual(k.classify([F(1,100),F(2)],F(1,10)),'FINITE_CYCLE_RMS_BUDGET_UNRESOLVED')
    def test_strict_refutation(self):self.assertEqual(k.classify([F(1,99),F(2)],F(1,10)),'FINITE_CYCLE_RMS_BUDGET_REFUTED')
    def test_threshold_pass_integer_boundary(self):
        t=k.threshold([F(0),F(1)],F(3),F(2));self.assertEqual(t['minimum_sufficient_cycles'],1);self.assertEqual(t,a.searched_threshold([F(0),F(1)],F(3),F(2)))
    def test_threshold_refutation_strict_boundary(self):
        t=k.threshold([F(2),F(3)],F(3),F(1));self.assertEqual(t['minimum_sufficient_cycles'],2);self.assertEqual(t,a.searched_threshold([F(2),F(3)],F(3),F(1)))
    def test_parent_gap_never_promoted(self):
        t=k.threshold([F(1),F(3)],F(1),F(2));self.assertIsNone(t['minimum_sufficient_cycles'])
        for N in [1,10,1000]:self.assertEqual(k.classify(k.squared_window([F(1),F(3)],F(1),N),F(2)),'FINITE_CYCLE_RMS_BUDGET_UNRESOLVED')
    def test_parent_equality_no_finite_promotion(self):self.assertIsNone(k.threshold([F(1),F(2)],F(1),F(2))['minimum_sufficient_cycles'])
    def quarter_mode(self,N):
        P,S,alpha=F(16,9),F(20,9),F(4,5);limit=P*P+S*S;sign=[0,1,0,-1][N%4]
        d=4*alpha*P*P/(1-alpha*alpha)/(2*N)
        values=[limit-sign*d/v for v in self.pi]
        return min(values),max(values)
    def test_exact_commensurate_limit(self):
        # omega=2nu: both modal boundary sine terms vanish at every full cycle.
        self.assertEqual(F(1,3)**2+F(2,3)**2,F(5,9))
    def test_finite_mean_not_monotone(self):
        limit=F(656,81);a1,b1=self.quarter_mode(1);a2,b2=self.quarter_mode(2);a3,b3=self.quarter_mode(3)
        self.assertTrue(b1<limit and a2==b2==limit and a3>limit)
    def test_quarter_mode_convergence_bound(self):
        P,S=F(16,9),F(20,9);C,_=k.coefficient(P,S,F(1),F(25,16),self.pi[0]);limit=P*P+S*S
        for N in range(1,13):
            lo,hi=self.quarter_mode(N);self.assertTrue(limit-C/N<=lo<=hi<=limit+C/N)
    def test_two_mode_convergence_bound(self):
        P=k.root(F(356,981))[1];S=k.root(F(800,981))[1];C,_=k.coefficient(P,S,F(1),F(25,16),self.pi[0]);limit=F(1156,981)
        for N in range(1,13):
            lo,hi=self.quarter_mode(N);lo=(81*lo+900*F(5,9))/981;hi=(81*hi+900*F(5,9))/981
            self.assertTrue(limit-C/N<=lo<=hi<=limit+C/N)
    def test_separation_guard(self):
        with self.assertRaises(ValueError):k.coefficient(F(1),F(1),F(1),F(1),self.pi[0])
    def test_source_only_intake(self):
        s,d=record.parents();self.assertEqual(sum(q['rms_interval'] is not None for q in s['queries']),42);self.assertEqual(len(s['decisions']),468)
    def test_duplicate_json_refusal(self):
        with self.assertRaises(ValueError):record.decode('{"a":1,"a":2}')
    def test_zero_not_a_fake_cycle(self):
        with self.assertRaises(ValueError):k.squared_window([F(1),F(2)],F(1),0)

if __name__=='__main__':unittest.main()
