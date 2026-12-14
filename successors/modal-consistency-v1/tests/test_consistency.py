"""Authored exact-image, endpoint, scaling and unresolved-boundary controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import record;import numeric;import model;import audit


class Consistency(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=record.load(record.HERE/'protocol.json');cls.inp=record.load(record.HERE/'inputs.json');cls.image=model.Image(cls.p)

    def domain(self,index):
        c=self.inp['domain_controls'][index];r=self.image.decide(numeric.I(c['S']),numeric.I(c['T']));self.assertEqual(r['status'],c['expected'])
        used=set();audit.decide(r,self.image.boundaries,used)

    def test_01_zero_first(self):self.domain(0)
    def test_02_negative_first(self):self.domain(1)
    def test_03_above_first_ceiling(self):self.domain(2)
    def test_04_below_second_floor(self):self.domain(3)
    def test_05_low_S_near_floor(self):self.domain(4)
    def test_06_low_S_large_second(self):self.domain(5)
    def test_07_transition_near_floor(self):self.domain(6)
    def test_08_transition_large_second(self):self.domain(7)
    def test_09_high_S_near_floor(self):self.domain(8)
    def test_10_high_S_above_massless(self):self.domain(9)
    def test_11_near_ceiling_above_massless(self):self.domain(10)
    def test_12_near_ceiling_near_floor(self):self.domain(11)

    def test_13_pi_and_trig_enclosures(self):
        self.assertTrue(3<Q(numeric.PI.lo)<Q(numeric.PI.hi)<Q(22,7));s=numeric.trig(numeric.PI/6)
        self.assertTrue(Q(s.lo)<=Q(1,2)<=Q(s.hi))

    def test_14_independent_trig_and_parity(self):
        a=numeric.trig(Q(1));b=numeric.trig(Q(-1));audit.enclosure(a.dump(),audit.trig(audit.D(1)),audit.trig(audit.D(1)))
        self.assertTrue(Q(a.lo)+Q(b.lo)<=0<=Q(a.hi)+Q(b.hi))

    def test_15_massless_signature_monotonicity(self):
        values=[numeric.sigma(Q(x)) for x in ['1/10','1','3/2']]
        self.assertTrue(all(a.hi<b.lo for a,b in zip(values,values[1:])));self.assertEqual(numeric.sigma(Q(0)).dump(),['1','1'])

    def test_16_boundary_endpoint_certificate(self):
        r=self.image.decide(numeric.I(2),numeric.I(3));key=r['boundary_id'];self.assertEqual(audit.check_boundary(key,self.image.boundaries[key]),2)

    def test_17_crossing_S_one(self):
        r=self.image.decide(numeric.I('99/100','101/100'),numeric.I(3));self.assertEqual(r['status'],'PHYSICAL_UNIQUE')
        self.assertEqual(audit.check_boundary(r['boundary_id'],self.image.boundaries[r['boundary_id']]),1)

    def test_18_floor_numerical_overlap_retained(self):
        r=self.image.decide(numeric.I('1/2'),numeric.ALPHA);self.assertEqual(r['status'],'UNRESOLVED_NUMERICAL_BOUNDARY')

    def test_19_ceiling_numerical_overlap_retained(self):
        r=self.image.decide(numeric.ALPHA,numeric.I(30));self.assertEqual(r['status'],'UNRESOLVED_NUMERICAL_BOUNDARY')

    def test_20_exact_finite_scaling(self):
        D,K,L=Q(2),Q(3),Q(1);C=L/D+1/K
        for cf in [Q(10001,10000),Q(10000,10001)]:
            self.assertEqual((L/(D/cf)+1/(K/cf))/C,cf);self.assertEqual((K/cf)*L/(D/cf),K*L/D);self.assertEqual(cf*(1/cf),1)

    def test_21_forced_boundary_forgery(self):
        r=self.image.decide(numeric.I(2),numeric.I(3));key=r['boundary_id'];fake=dict(self.image.boundaries[key],massless_T_interval=['0','0'])
        with self.assertRaises(AssertionError):audit.check_boundary(key,fake)

    def test_22_source_data_only_intake(self):
        src=record.source(self.inp);self.assertEqual(len(src),35);self.assertEqual(sum(len(r['source_beta_intervals']) for r in src),70)
        self.assertEqual(sum(r['mu']=='0' for r in src),7)

    def test_23_parent_mode_branch_endpoints(self):
        src=record.source(self.inp);values=audit.exact_signatures(src[0]);self.assertTrue(values[0][0]>0 and values[1][0]>values[0][1])

    def test_24_no_massless_boundary_clipping(self):
        r=self.image.decide(numeric.I(2),numeric.I(3));limit=self.image.boundaries[r['boundary_id']]['massless_T_interval']
        u=self.image.decide(numeric.I(2),numeric.I(*limit));self.assertEqual(u['status'],'UNRESOLVED_NUMERICAL_BOUNDARY')


if __name__=='__main__':unittest.main()
