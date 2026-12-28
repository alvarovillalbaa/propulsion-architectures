"""T2 distinct authored dimensionless/geometry tests, not source speed sweep."""
from copy import deepcopy
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import modal,spectral,independent_check,study


class ModalTests(unittest.TestCase):
    def test_two_discretizations_and_nested_eigenvalues(self):
        previous=None
        ref=spectral.solve(F(1,5),F(23),12)
        for n in (2,4,8):
            result=modal.eigensystem('0.2','23',n)
            vals=[D(x['lambda']) for x in result['modes']]
            self.assertEqual(vals,sorted(vals))
            if previous:self.assertTrue(all(a<=b for a,b in zip(vals,previous)))
            previous=vals
        with localcontext(modal.context()):
            for a,b in zip(vals,ref['modes']):self.assertLess(abs(a-b['lambda'])/b['lambda'],D('.002'))

    def test_known_zero_spin_cantilever(self):
        ref=spectral.zero_spin_roots();modes=modal.eigensystem('0.2','0',8)['modes']
        with localcontext(modal.context()):
            for a,b in zip(modes,ref):self.assertLess(abs(D(a['lambda'])-b)/b,D('.002'))
            for value,approx in zip(ref,('1.875','4.694','7.855')):self.assertLess(abs(value.sqrt().sqrt()-D(approx)),D('.001'))

    def test_manufactured_quadratic_mass_bending_geometric_forms(self):
        with localcontext(spectral.context()):
            n=4;v=[]
            for i in range(n+1):s=D(i)/n;v.extend((s*s,2*s))
            mass,bend,geo,_,_=independent_check.field(v,n,D(23),D('.2'),D(1))
            self.assertLess(abs(mass-D(1)/5),D('1e-90'))
            self.assertLess(abs(bend-4),D('1e-90'))
            self.assertLess(abs(geo-D(23)/3),D('1e-90'))

    def test_exact_polynomial_matrices(self):
        _,b,g,m=spectral.exact_matrices(4,F(1,5))
        self.assertEqual(m[0][0],F(1,5));self.assertEqual(b[0][0],4);self.assertEqual(g[0][0],F(1,3))

    def test_jacobi_known_symmetric_matrix(self):
        with localcontext(spectral.context()):
            values,_,_=spectral.jacobi([[D(2),D(1)],[D(1),D(2)]])
            self.assertLess(abs(min(values)-1),D('1e-90'));self.assertLess(abs(max(values)-3),D('1e-90'))

    def test_squared_speed_stiffening(self):
        values=[[D(x['lambda']) for x in modal.eigensystem('0.2',k,4)['modes']] for k in ('0','23','46')]
        self.assertTrue(all(a<b<c for a,b,c in zip(*values)))

    def test_indexed_modes_mass_norm_and_orthogonality(self):
        result=modal.eigensystem('0.2','23',4)
        self.assertLess(D(result['maximum_mass_cross_inner_product']),D('1e-25'))
        for rank,m in enumerate(result['modes'],1):
            self.assertEqual(m['inertia_counts'],[rank-1,rank]);self.assertEqual(m['vector'][:2],['0','0'])
            self.assertGreater(D(m['vector'][-2]),0);self.assertLess(abs(D(m['mass_norm'])-1),D('1e-35'))

    def test_caller_decimal_context_isolated(self):
        expected=modal.eigensystem('0.2','23',2);old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(modal.eigensystem('0.2','23',2),expected);self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)

    def test_geometry_scaling_and_regime(self):
        card={'geometry':{'span_m':'0.3','chord_m':'0.03','thickness_m':'0.004','root_radius_m':'0.02'},
              'material':{'youngs_modulus_Pa':'70000000000','density_kg_m3':'2700','qualified_allowable_Pa':None},
              'criteria':{'min_slenderness':'10','max_normal_strain':'0.005'}}
        a=modal.parameters(card,'720');b=deepcopy(card);b['geometry']['chord_m']='0.06';b=modal.parameters(b,'720')
        with localcontext(modal.context()):
            self.assertLess(abs(a['kappa']-b['kappa']),D('1e-65'));self.assertLess(abs(a['omega_scale']-b['omega_scale']),D('1e-65'))
        self.assertTrue(a['model_regime_admitted'])
        wrong=deepcopy(card);wrong['geometry']['thickness_m']='0.04';self.assertFalse(modal.parameters(wrong,'720')['model_regime_admitted'])
        with self.assertRaises(ValueError):modal.parameters(card,'-1')

    def test_invalid_basis_and_mesh(self):
        for n in (True,1,3,256):
            with self.assertRaises(ValueError):modal.eigensystem('0.2','23',n)
        with self.assertRaises(ValueError):spectral.solve(F(1,5),F(23),25)

    def test_strict_json_and_source_admission(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        card,protocol,matrix=study.sources();self.assertEqual(len(matrix['rpm_values']),13);self.assertIsNone(card['material']['qualified_allowable_Pa'])


if __name__=='__main__':unittest.main()
