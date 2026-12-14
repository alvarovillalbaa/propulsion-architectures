"""Exact algebra and disjoint pseudo-beam development,not source-card results."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import identify
import reference
import study

CARD={'geometry':{'span_m':'0.39','thickness_m':'0.009','root_radius_m':'0.07','chord_m':'0.032'},
      'material':{'youngs_modulus_Pa':'72000000000','density_kg_m3':'2600','qualified_allowable_Pa':None},
      'criteria':{'min_slenderness':'10','max_normal_strain':'0.005'}}


class IdentifyTests(unittest.TestCase):
    def test_exact_inverse_and_box_vertices(self):
        p=identify.pair('1/100','1/50','1/3',['1/1000000'])
        self.assertEqual(p['inverse_group_jacobian_exact'],[['4','-2'],['-100','100']])
        self.assertEqual(list(map(F,p['authored_error_boxes'][0]['group_log_error_radius_exact'])),[F(6,1000000),F(200,1000000)])
        J=[list(map(F,row)) for row in p['group_jacobian_exact']]
        for v in p['authored_error_boxes'][0]['corners']:
            x=list(map(F,v['group_log_error_exact']));y=list(map(F,v['observed_log_RPM_error_exact']))
            self.assertEqual([sum(a*b for a,b in zip(row,x)) for row in J],y)

    def test_two_exact_structural_nulls(self):
        p=identify.pair('1/100','1/50','0.25',['1/1000'])
        for row in p['full_jacobian_exact']:
            for v in p['structural_null_vectors_exact']:
                self.assertEqual(sum(a*b for a,b in zip(map(F,row),map(F,v))),0)

    def test_rank_deficient_pair_refused(self):
        with self.assertRaises(ArithmeticError):identify.pair('1/100','1/100','1/3',['1/1000'])

    def test_exact_shear_factor_property_ambiguity(self):
        self.assertEqual(identify.e.parameters(CARD,'1/3','5/6'),identify.e.parameters(CARD,'1/4','25/32'))

    def test_pseudo_FE_mode_and_energy_derivative(self):
        source=identify.e.fe_roots(CARD,'1/3','5/6',8,2,'3000')
        out=identify.fe_sensitivity(CARD,'1/3','5/6',source)
        with localcontext(identify.context()):
            self.assertLess(out['weak_residual'],D('1e-40'))
            self.assertLess(abs(out['elastic_form']-out['bending_form']-out['weighted_shear_form']),D('1e-60'))
            self.assertEqual(F(out['log_sigma_sensitivity_exact']),F(out['log_sigma_sensitivity']))

    def test_pseudo_polynomial_derivative_finite_difference(self):
        out=reference.spectrum(CARD,'1/3','5/6',6,2)
        fd=reference.finite_differences(CARD,'1/3','5/6',6,2,['0.001','0.0005'])
        with localcontext(identify.context()):
            self.assertLess(abs(out['log_sigma_sensitivity']-fd['Richardson_derivative']),D('1e-12'))

    def test_private_context_and_condition_number(self):
        expected=identify.pair('1/100','1/50','1/3',['1/1000000'])
        self.assertGreater(expected['two_norm_condition_number'],1)
        old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().traps[Inexact]=True
            self.assertEqual(identify.pair('1/100','1/50','1/3',['1/1000000']),expected)
            self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)

    def test_strict_evidence_JSON(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)

    def test_exposed_source_case_counts(self):
        _,p,parent,_=study.sources()
        self.assertEqual(len(p['poisson_ratios'])*len(p['harmonics'])*len(p['FE_elements']),18)
        self.assertEqual(18//2*len(p['authored_log_RPM_error_budgets'])*4*2,216)
        self.assertEqual(sum(r['harmonic'] in [2,3] for r in parent['roots']),18)


if __name__=='__main__':unittest.main()
