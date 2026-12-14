"""Small envelope,strict-power,algebraic and forgery controls."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[2];sys.path.insert(0,str(HERE))
import peak_records as record
import peak_math as primary
import peak_audit as audit

def pts(a,b,channel):
    return [{'id':channel+str(i),'x':Q(i),'lower':Q(y),'upper':Q(y),'channel':channel} for i,y in enumerate([a,b])]
def pool(channels,shape,L):
    return {k:primary.envelope(channels[c],shape,L,u) for k,c,u in [('T_lo','CT',False),('T_hi','CT',True),('P_lo','CP',False),('P_hi','CP',True)]}
def peak(parts):return primary.maximum([[Q(x) for x in p] for p in parts])

class PeakTests(unittest.TestCase):
    def test_01_constant_envelope(self):
        p=pts('1/5','1/5','CT');r=primary.envelope(p,'LIPSCHITZ',Q(0),False);self.assertEqual(r[0][2:4],[Q(0),Q(1,5)])
    def test_02_lipschitz_lower_v(self):
        p=pts(1,1,'CT');r=primary.envelope(p,'LIPSCHITZ',Q(1),False);self.assertEqual(primary.line_at(r,Q(1,2)),(Q(-1),Q(1)))
    def test_03_envelope_audit(self):
        for shape in ['LIPSCHITZ','NONINCREASING_LIPSCHITZ']:
            for upper in [False,True]:
                p=pts('1/5','1/10','CT');audit.check_envelope(primary.envelope(p,shape,Q(1),upper),p,shape,Q(1),upper,Counter())
    def test_04_fixed_zero_slope_required(self):self.assertEqual(primary.needed({'CT':pts(0,1,'CT')},'LIPSCHITZ',Q(0))[0],Q(1,2))
    def test_05_monotone_rise_floor(self):self.assertEqual(primary.needed({'CT':pts(0,1,'CT')},'NONINCREASING_LIPSCHITZ',Q(10))[0],Q(1,2))
    def test_06_lipschitz_fits_rise(self):self.assertEqual(primary.needed({'CT':pts(0,1,'CT')},'LIPSCHITZ',Q(1))[0],0)
    def test_07_duplicate_conflict(self):
        p=pts(0,1,'CT');p[1]['x']=Q(0);self.assertEqual(primary.needed({'CT':p},'LIPSCHITZ',Q(100))[0],Q(1,2))
    def test_08_epsilon_translation(self):
        c={'CT':pts(1,1,'CT'),'CP':pts(1,1,'CP')};p=pool(c,'LIPSCHITZ',Q(0));r=primary.cells(p,Q(1,10),True)
        self.assertEqual(r[0][2:],[Q(0),Q(11,10),Q(0),Q(9,10)])
    def test_09_constant_ratio_peak(self):self.assertEqual(peak([[0,1,0,1,0,2]])['lower'],Q(1,2))
    def test_10_negative_thrust_clip(self):self.assertEqual(peak([[0,1,0,-1,0,1]])['upper'],0)
    def test_11_interior_quadratic(self):
        r=peak([[0,1,-1,1,0,1]]);self.assertEqual((r['lower'],r['upper'],r['interior_maxima']),(Q(1,4),Q(1,4),1))
    def test_12_irrational_maximum(self):
        parts=[[Q(0),Q(1),Q(-1),Q(1),Q(1),Q(1)]];r=primary.maximum(parts);lo,hi=audit.stationary(*parts[0]);self.assertLessEqual(lo,hi)
        self.assertLess(r['upper']-r['lower'],Q(1,10**20))
    def test_13_increasing_thrust_no_interior_max(self):self.assertEqual(peak([[0,1,1,1,0,1]])['lower'],2)
    def test_14_removable_right_limit(self):
        r=peak([[1,2,-1,2,-2,4]]);self.assertEqual(r['upper'],1);self.assertEqual(r['one_sided_limits'],1);self.assertLess(r['lower'],1)
    def test_15_zero_J_cancellation(self):
        r=peak([[0,1,0,1,1,0]]);self.assertEqual(r['upper'],1);self.assertEqual(r['one_sided_limits'],1)
    def test_16_both_zero_left_limit(self):self.assertEqual(peak([[0,1,1,0,1,0]])['upper'],1)
    def test_17_power_pole(self):self.assertIsNotNone(primary.unbounded_witness([[Q(0),Q(1),Q(0),Q(1),Q(0),Q(0)]]))
    def test_18_nonpropulsive_power_zero(self):self.assertIsNone(primary.unbounded_witness([[Q(0),Q(1),Q(0),Q(-1),Q(0),Q(0)]]))
    def test_19_query_incompatible(self):
        c={'CT':pts(0,1,'CT'),'CP':pts(1,1,'CP')};p=pool(c,'LIPSCHITZ',Q(0));self.assertEqual(primary.query(p,c,'LIPSCHITZ',Q(0),Q(0),80)['status'],'INCOMPATIBLE')
    def test_20_query_unbounded(self):
        c={'CT':pts(1,1,'CT'),'CP':pts('1/10','1/10','CP')};p=pool(c,'LIPSCHITZ',Q(1));self.assertEqual(primary.query(p,c,'LIPSCHITZ',Q(1),Q(0),80)['status'],'UNBOUNDED_PEAK_SUPREMUM')
    def test_21_query_constant_finite(self):
        c={'CT':pts('1/5','1/5','CT'),'CP':pts('1/10','1/10','CP')};p=pool(c,'LIPSCHITZ',Q(0));q=primary.query(p,c,'LIPSCHITZ',Q(0),Q(0),80)
        self.assertEqual(q['status'],'FINITE_PEAK_RANGE');self.assertEqual(q['maximum_peak']['lower'],2)
    def test_22_monotone_constant_power(self):
        c={'CT':pts('1/5','-1/10','CT'),'CP':pts('1/20','1/20','CP')};p=pool(c,'NONINCREASING_LIPSCHITZ',Q(1));q=primary.query(p,c,'NONINCREASING_LIPSCHITZ',Q(1),Q(0),80)
        self.assertEqual(q['status'],'FINITE_PEAK_RANGE');self.assertEqual(q['maximum_peak']['lower'],Q(14,5))
    def test_23_negative_rows_retained(self):
        c={'CT':pts('1/5','-1/10','CT'),'CP':pts('1/20','1/20','CP')};p=pool(c,'LIPSCHITZ',Q(1));self.assertLess(primary.line_at(p['T_hi'],Q(1))[0]+primary.line_at(p['T_hi'],Q(1))[1],0)
    def test_24_sqrt_exact(self):self.assertEqual(audit.sqrt_interval(Q(4,9)),(Q(2,3),Q(2,3)))
    def test_25_sqrt_irrational(self):
        a,b=audit.sqrt_interval(Q(2));self.assertLess(a*a,2);self.assertGreater(b*b,2)
    def test_26_forged_cone(self):
        p=pts(1,1,'CT');r=primary.envelope(p,'LIPSCHITZ',Q(1),False);r[0][3]+=1
        with self.assertRaises(AssertionError):audit.check_envelope(r,p,'LIPSCHITZ',Q(1),False,Counter())
    def test_27_peak_certificate(self):
        c={'CT':pts(1,0,'CT'),'CP':pts(1,1,'CP')};p=pool(c,'NONINCREASING_LIPSCHITZ',Q(1));parts=audit.parts(p,Q(0),True);r=primary.maximum(parts)
        audit.check_peak(record.pack(r),parts,p,Q(0),True,Counter())
    def test_28_primary_import_guard(self):
        with self.assertRaises(AssertionError):audit.independent_process()
    def test_29_bad_shape(self):
        with self.assertRaises(ValueError):primary.envelope(pts(1,1,'CT'),'OTHER',Q(1),True)
    def test_30_exclusive_strict_records(self):
        with tempfile.TemporaryDirectory(prefix='peak-unit-') as d:
            p=Path(d)/'record.json';record.write(p,{'q':Q(1,3)});self.assertEqual(record.load(p),{'q':'1/3'})
            with self.assertRaises(FileExistsError):record.write(p,{})
            p.write_text('{"x":1,"x":2}')
            with self.assertRaises(ValueError):record.load(p)

if __name__=='__main__':unittest.main()
