"""Disjoint pseudo geometry and exact observation-algebra development tests."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import observe
import reference
import study

CARD={'geometry':{'chord_m':'0.03','thickness_m':'0.01','span_m':'0.5'},
      'material':{'youngs_modulus_Pa':'75000000000','density_kg_m3':'2500'}}


class ObserveTests(unittest.TestCase):
    def test_Machin_enclosure_and_identity(self):
        cert=observe.pi_certificate();lo,hi=map(F,cert['Machin_inner_exact']);outer=list(map(F,cert['pi_outer_exact']))
        self.assertTrue(outer[0]<=lo<hi<=outer[1])
        z=(F(1),F(1,5))
        for _ in range(2):z=(z[0]*z[0]-z[1]*z[1],2*z[0]*z[1])
        real=z[0]+z[1]/239;imag=z[1]-z[0]/239
        self.assertEqual(real,imag);self.assertGreater(real,0)

    def test_section_enclosures_nested_and_Prandtl_intersects(self):
        a=observe.section(CARD,8);b=observe.section(CARD,16);r=reference.section(CARD,16)
        self.assertLessEqual(F(a['J_lower_exact']),F(b['J_lower_exact']))
        self.assertGreaterEqual(F(a['J_upper_exact']),F(b['J_upper_exact']))
        self.assertLessEqual(max(F(b['J_lower_exact']),F(r['J_lower_exact'])),min(F(b['J_upper_exact']),F(r['J_upper_exact'])))
        self.assertLess(F(b['J_upper_exact']),F('0.03')*F('0.01')**3/3)

    def test_frequency_and_exact_geometry_scaling(self):
        sec=observe.section(CARD,16);out=observe.frequency(CARD,'0.2',sec)
        doubled={'geometry':{k:str(F(v)*2) for k,v in CARD['geometry'].items()},'material':CARD['material']}
        other=observe.frequency(doubled,'0.2',observe.section(doubled,16))
        with localcontext(observe.context()):self.assertLess(abs(out['frequency_Hz']/2-other['frequency_Hz']),D('1e-80'))
        self.assertLess(F(out['frequency_lower_exact']),F(out['frequency_upper_exact']))

    def test_exact_augmented_inverse(self):
        p=observe.augmented('1/100','1/50','0.25',['1e-6'],['0','0.001'])
        inv=reference.inverse(p['J_exact'])
        self.assertEqual(inv,[[F(v) for v in row] for row in p['inverse_exact']])
        self.assertEqual(inv,[[F(4),F(-2),F(0)],[F(0),F(0),F(2)],[F(-96),F(98),F(-2)]])
        self.assertEqual([len(v['corners']) for v in p['error_boxes']],[8,16])
        self.assertEqual(F(p['error_boxes'][0]['conditional_nu_linear_radius_exact']),F(10,1000000))
        self.assertEqual(F(p['error_boxes'][1]['conditional_nu_linear_radius_exact']),F(10,1000000)+F(5,4000))

    def test_known_and_unknown_geometry_nulls(self):
        p=observe.augmented('1/100','1/50','0.25',['1e-6'],['0'])
        for row in p['full_material_J_exact']:
            self.assertEqual(sum(a*b for a,b in zip(map(F,row),map(F,p['remaining_common_scale_null_exact']))),0)
        for row in p['extended_material_logQ_J_exact']:
            self.assertEqual(sum(a*b for a,b in zip(map(F,row),map(F,p['free_logQ_additional_null_exact']))),0)
        self.assertNotEqual(sum(a*b for a,b in zip(map(F,p['full_material_J_exact'][2]),[0,1,0,-1])),0)

    def test_two_condition_algorithms(self):
        p=observe.augmented('1/100','1/50','0.25',['1e-6'],['0'])
        other=reference.condition(p['J_exact'])
        with localcontext(observe.context()):self.assertLess(abs(p['two_norm_condition_number']/other['condition_number']-1),D('1e-50'))

    def test_invalid_geometry_and_rank(self):
        with self.assertRaises(ValueError):observe.section({'geometry':{'chord_m':'0','thickness_m':'0.01','span_m':'0.5'}},8)
        with self.assertRaises(ArithmeticError):observe.augmented('1/100','1/100','0.25',['1e-6'],['0'])

    def test_private_decimal_context(self):
        expected=observe.section(CARD,8);old=getcontext().copy()
        try:
            getcontext().prec=7;getcontext().traps[Inexact]=True
            self.assertEqual(observe.section(CARD,8),expected);self.assertEqual(getcontext().prec,7)
        finally:setcontext(old)

    def test_strict_evidence_JSON(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)

    def test_source_matrix_and_vertex_counts(self):
        _,p,parent,parent_audit=study.sources()
        self.assertEqual(len(p['poisson_ratios'])*len(p['source_sensitivity_spaces']),6)
        self.assertEqual(6*3*(8+16+16),720)
        for nu in p['poisson_ratios']:
            for basis in p['source_sensitivity_spaces']:
                rows,_=study.source_pair(parent,parent_audit,nu,basis)
                self.assertEqual([r['harmonic'] for r in rows],[2,3])


if __name__=='__main__':unittest.main()
