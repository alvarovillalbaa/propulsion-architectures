"""Authored critical-point, conditional-route and true counterexample controls."""
import copy
from fractions import Fraction as Q
from decimal import localcontext
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import records;import numeric;import model;import audit


class Interior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=records.load(records.HERE/'protocol.json');cls.inp=records.load(records.HERE/'inputs.json');cls.parent=records.parent();cls.star=numeric.critical(cls.p)

    def check_rule(self,Rmin,Rmax,T,bad=None,physical=True):
        a,b,c=map(lambda x:numeric.I(*x) if isinstance(x,tuple) else numeric.I(x),[Rmin,Rmax,T])
        first=model.rule(bad or [],physical,a,b,c,self.star)
        second=audit.independent_rule(bad or [],physical,a.dump(),b.dump(),c.dump(),records.pack(self.star));self.assertEqual(first,second);return first

    def test_01_critical_branch(self):
        b0,b1=map(Q,self.star['beta2_interval']);self.assertTrue(Q(numeric.PI.hi)<b0<b1<5*Q(numeric.PI.lo)/4)

    def test_02_stationarity(self):
        lo,hi=map(Q,self.star['stationarity_residual']);self.assertTrue(lo<=0<=hi)

    def test_03_ratio_above_nine(self):self.assertGreater(Q(self.star['ratio_interval'][0]),9)
    def test_04_support_inside_counterexample_endpoints(self):self.assertTrue(1<Q(self.star['kappa_interval'][0])<Q(self.star['kappa_interval'][1])<10)

    def test_05_independent_root_refinement(self):
        with localcontext() as ctx:ctx.prec=180;audit.critical_check(records.pack(self.star))

    def test_06_parent_corner_is_retained(self):
        self.assertEqual(self.check_rule(1,100,100,bad=['authored-negative'],physical=False)[0],'HAS_INCOMPATIBLE_CORNER')

    def test_07_missing_corner_premise(self):self.assertEqual(self.check_rule(1,2,100,physical=False)[0],'UNRESOLVED_PARENT_CORNER')
    def test_08_below_critical_route(self):self.assertEqual(self.check_rule('9','91/10',100)[1],'BELOW_CRITICAL_RATIO')
    def test_09_above_critical_route(self):self.assertEqual(self.check_rule('100','101',100)[1],'ABOVE_CRITICAL_RATIO')

    def test_10_global_minimum_route(self):
        self.assertEqual(self.check_rule(9,100,Q(self.star['T_interval'][0])/2)[1],'BELOW_GLOBAL_MASSLESS_MINIMUM')

    def test_11_critical_overlap_is_not_clipped(self):
        self.assertEqual(self.check_rule(9,100,tuple(self.star['T_interval']))[0],'UNRESOLVED_CRITICAL_BOUNDARY')

    def test_12_actual_counterexample(self):
        c=model.counterexample(self.parent,self.star,self.inp);self.assertTrue(c['both_endpoint_readouts_physical'] and c['critical_interior_readout_incompatible'])

    def test_13_counterexample_has_strict_T_gap(self):
        c=model.counterexample(self.parent,self.star,self.inp);self.assertTrue(Q(self.star['T_interval'][1])<c['normalized_c']<min(Q(e['massless_T_interval'][0]) for e in c['endpoints']))

    def test_14_counterexample_is_one_dimensional(self):
        c=model.counterexample(self.parent,self.star,self.inp);self.assertEqual(c['normalized_q2'],1);self.assertTrue(c['one_dimensional_authored_readout_box']);self.assertFalse(c['independent_physical_observation'])

    def test_15_counterexample_independent_audit(self):
        c=records.pack(model.counterexample(self.parent,self.star,self.inp))
        with localcontext() as ctx:ctx.prec=180;audit.check_counterexample(c,self.parent,records.pack(self.star),self.inp,audit.pi())

    def test_16_counterexample_forged_compatibility(self):
        c=records.pack(model.counterexample(self.parent,self.star,self.inp));c['critical_interior_readout_incompatible']=False
        with localcontext() as ctx:
            ctx.prec=180
            with self.assertRaises(AssertionError):audit.check_counterexample(c,self.parent,records.pack(self.star),self.inp,audit.pi())

    def test_17_counterexample_forged_T(self):
        c=records.pack(model.counterexample(self.parent,self.star,self.inp));c['normalized_c']='0'
        with localcontext() as ctx:
            ctx.prec=180
            with self.assertRaises(AssertionError):audit.check_counterexample(c,self.parent,records.pack(self.star),self.inp,audit.pi())

    def test_18_counterexample_endpoint_order(self):
        wrong=dict(self.inp,counterexample_endpoint_kappas=list(reversed(self.inp['counterexample_endpoint_kappas'])))
        with self.assertRaises(AssertionError):model.counterexample(self.parent,self.star,wrong)

    def test_19_critical_root_forgery(self):
        s=copy.deepcopy(records.pack(self.star));s['beta2_interval']=['0','0']
        with localcontext() as ctx:
            ctx.prec=180
            with self.assertRaises(AssertionError):audit.critical_check(s)

    def test_20_ratio_cancels_compliance(self):
        s=self.parent['source_cases'][0];a=Q(s['source_beta_intervals'][0][0])**2;b=Q(s['source_beta_intervals'][1][0])**2
        for cf in [Q(1,3),Q(7,2)]:self.assertEqual((cf*b)/(cf*a),b/a)

    def test_21_derivative_algebra(self):
        for k in map(Q,['1/10','1','10','100']):
            l1,l2=Q(1,2),Q(10);B=k*(k+1);dlnR=2/(B+l2)-2/(B+l1)
            self.assertEqual(dlnR,-2*(l2-l1)/((B+l1)*(B+l2)))
            self.assertEqual((1+1/k)*2*l2/(B+l2)-l2/k**2,l2/k**2*(B-l2)/(B+l2))

    def test_22_parent_proof_reuse_is_complete(self):
        self.assertEqual((len(self.parent['source_cases']),len(self.parent['boxes']),len(self.parent['vertices'])),(35,70,560))

    def test_23_existing_full_box_control(self):
        b=next(b for b in self.parent['boxes'] if b['status']=='ALL_READOUTS_PHYSICAL_CERTIFIED');s=next(s for s in self.parent['source_cases'] if s['case_id']==b['case_id']);vs=[v for v in self.parent['vertices'] if v['box_id']==b['box_id']]
        self.assertEqual(model.box(b,s,vs,self.star)['status'],'ALL_READOUTS_PHYSICAL_CERTIFIED')

    def test_24_existing_mixed_box_control(self):
        b=next(b for b in self.parent['boxes'] if b['status']=='HAS_INCOMPATIBLE_CORNER');s=next(s for s in self.parent['source_cases'] if s['case_id']==b['case_id']);vs=[v for v in self.parent['vertices'] if v['box_id']==b['box_id']]
        r=model.box(b,s,vs,self.star);self.assertEqual(r['status'],'HAS_INCOMPATIBLE_CORNER');self.assertEqual(r['incompatible_corner_ids'],b['incompatible_corner_ids'])


if __name__=='__main__':unittest.main()
