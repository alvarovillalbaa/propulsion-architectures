"""Development fixtures use distinct geometry/spin, outside registered windows."""
from copy import deepcopy
from decimal import Decimal as D, localcontext, getcontext, setcontext, Inexact, ROUND_UP
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import response as r
import reference
import audit
import study

CARD={'geometry':{'span_m':'0.3','chord_m':'0.03','thickness_m':'0.004','root_radius_m':'0.06'},
      'material':{'youngs_modulus_Pa':'70000000000','density_kg_m3':'2700','qualified_allowable_Pa':None},
      'criteria':{'min_slenderness':'10','max_deflection_span_fraction':'0.05','max_slope_rad':'0.1','max_normal_strain':'0.005'}}

class ResponseTests(unittest.TestCase):
    def test_complex_arithmetic(self):
        with localcontext(r.context()):
            z=r.Z(2,3)/r.Z(4,-1)
            self.assertLess(abs(z-r.Z(D(5)/17,D(14)/17)),D('1e-75'))
            self.assertEqual((r.Z(2,3)*r.Z(4,-1)).pair(),r.Z(11,10).pair())
    def test_complex_symmetric_transpose_solve(self):
        with localcontext(r.context()):
            A=[{0:r.Z(4,2)},{0:r.Z(1,-1),1:r.Z(3,1)}];expected=[r.Z(2,-1),r.Z(-3,4)]
            b=[A[0][0]*expected[0]+A[1][0]*expected[1],A[1][0]*expected[0]+A[1][1]*expected[1]]
            u=r.band_solve(A,b)
            self.assertTrue(all(abs(a-b)<D('1e-75') for a,b in zip(u,expected)))
    def test_scalar_phase_and_power(self):
        with localcontext(r.context()):
            z=r.Z(1)/r.Z(0,D('.2'))
            self.assertEqual(z.i,D(-5));self.assertEqual(-z.i,D('.2')*z.norm2())
    def test_static_analytic_both_shapes(self):
        with localcontext(r.context()):
            p=r.physical(CARD,'0',1,'0','12'); expected=p['force_scale']/8
            for shape,factor in (('uniform',D(1)),('triangular',D(22)/15)):
                out,_,_=r.fe(CARD,'0',1,'0','12',shape,8)
                self.assertLess(abs(D(out['tip_u'][0])-factor*expected),D('1e-40'))
                self.assertEqual(D(out['tip_u'][1]),0)
    def test_distinct_dynamic_bases_and_field_forms(self):
        with localcontext(r.context()):
            a,p,_=r.fe(CARD,'720',2,'.03','12','triangular',8)
            b,_,_=reference.solve(CARD,'720',2,'.03','12','triangular',12)
            self.assertLess(audit.probe_gap(a,b),D('1e-4'))
            self.assertLess(a['power_relative_gap'],D('1e-35'))
            # Explicit vector at a development mesh; production only stores FE64.
            B,G,M=r.matrices(p['eta'],8);old=r.parent('modal.py')
            A=[{j:r.Z(v+p['kappa']*G[i].get(j,D(0))-p['drive2']*M[i].get(j,D(0)),p['gamma']*M[i].get(j,D(0))) for j,v in row.items()} for i,row in enumerate(B)]
            u=r.band_solve(A,[p['force_scale']*x for x in r.load(8,'triangular')]);q,res=audit.field_readback(u,8,p,'triangular')
            self.assertLess(res,D('1e-35'))
            self.assertTrue(all(audit.gap(v,a['forms'][k])<D('1e-35') for k,v in q.items()))
    def test_exact_complex_field_bounds(self):
        with localcontext(r.context()):
            b=r.rational_field_bounds([(D(0),D(1),[r.Z(),r.Z(),r.Z(3,4)])])
            self.assertEqual(b,[(D(5),D(5)),(D(10),D(10)),(D(10),D(10))])
            lo,hi=r.sqrt_interval(F(2));self.assertLessEqual(lo*lo,F(2));self.assertGreaterEqual(hi*hi,F(2))
    def test_large_response_preserved_as_outside(self):
        with localcontext(r.context()):
            p=r.physical(CARD,'720',2,'.03','12');rows=r.regimes(CARD,p,[(D(0),D(1),[r.Z(),r.Z(),r.Z(1)])])
            self.assertTrue(all(x['status']=='OUTSIDE_AUTHORED_LINEAR_REGIME' for x in rows))
            self.assertGreater(rows[1]['bounds']['deflection_span_fraction']['lower'],rows[0]['bounds']['deflection_span_fraction']['lower'])
    def test_private_context(self):
        expected=reference.solve(CARD,'720',2,'.03','12','uniform',4)[0];old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            actual=reference.solve(CARD,'720',2,'.03','12','uniform',4)[0]
            self.assertEqual(study.encoded(expected),study.encoded(actual));self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)
    def test_strict_json_and_sources(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        _,protocol,roots,lam=study.sources();self.assertEqual(len(study.cases(protocol,roots)),60);self.assertGreater(D(lam),12)
    def test_singular_pivot_refused(self):
        with self.assertRaises(ArithmeticError):r.band_solve([{0:r.Z()}],[1])
    def test_invalid_shape_refused(self):
        with self.assertRaises(ValueError):r.load(4,'unknown')

if __name__=='__main__':unittest.main()
