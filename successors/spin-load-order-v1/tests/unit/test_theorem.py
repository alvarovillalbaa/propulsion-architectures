"""T1 identities and T2 authored section fixtures; no empirical data."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import science
import study


class IdentitiesT1(unittest.TestCase):
    data_tier='T1'

    def test_root_equality(self):
        self.assertEqual(study.compare(['0','0'],['0','0'])['status'],'EXACT_EQUALITY')

    def test_strict_order(self):
        self.assertEqual(study.compare(['2','3'],['0','1'])['slow_minus_fast'],['1','3'])

    def test_overlap_is_retained(self):
        self.assertEqual(study.compare(['1','3'],['2','4'])['status'],'UNRESOLVED_OVERLAP')

    def test_contrary_interval_is_retained(self):
        self.assertEqual(study.compare(['0','1'],['2','3'])['status'],'CONTRARY_INTERVAL')

    def test_integer_decimal_exponents(self):
        self.assertEqual(audit.atom('1.250E-2'),(1250,100000))
        self.assertEqual(audit.atom('-3E2'),(-300,1))

    def test_integer_fraction_cross_products(self):
        p=audit.subtract('1.25','2.5E-1')
        self.assertTrue(audit.same_rational('1',p))
        self.assertFalse(audit.same_rational('2',p))

    def test_finite_decimal_required(self):
        with self.assertRaises(ValueError):audit.atom('NaN')

    def test_boole_quartic_identity(self):
        self.assertEqual(audit.boole([Q(0)]*4+[Q(1)],Q(0),Q(1)),Q(1,5))

    def test_counterexample_has_equal_force_moment_cap(self):
        c=science.counterexample()
        for bands in [c['central_bands'],c['split_bands']]:
            self.assertEqual(c['cap']*sum(b-a for a,b in bands),Q(1))
            self.assertEqual(c['cap']*sum((b*b-a*a)/2 for a,b in bands),Q(5,6))

    def test_positive_tension_is_not_sufficient(self):
        c=science.counterexample()
        self.assertLess(c['split_minus_central'],0)
        self.assertTrue(all(1 <= science.at(c['N_rational_denominator'],Q(j,20)) <= 4 for j in range(21)))

    def test_manufactured_slope_equation(self):
        c=science.counterexample()
        for j in range(21):
            x=Q(j,20)
            u=science.at(c['unit_slope_coefficients'],x)
            self.assertEqual(-1+Q(6,5)*x-12*u/science.at(c['N_rational_denominator'],x),-1)

    def test_unit_boundary_conditions_and_concavity(self):
        c=science.counterexample();u=c['unit_slope_coefficients']
        self.assertEqual(science.at(u,Q(0)),0)
        derivative=[j*v for j,v in enumerate(u) if j]
        self.assertEqual(science.at(derivative,Q(1)),0)
        self.assertLess(science.at(derivative,Q(5,6)),0)

    def test_independent_counterexample_integration(self):
        c=science.counterexample();w=c['unit_influence_coefficients']
        for bands,key in [(c['central_bands'],'central_displacement'),(c['split_bands'],'split_displacement')]:
            self.assertEqual(12*sum(audit.boole(w,a,b) for a,b in bands),c[key])


class SectionsT2(unittest.TestCase):
    data_tier='T2'

    def fixture(self):
        return {'case':'fixture','input':{'segments':[
            {'r_inner_m':'0','r_outer_m':'1/2','chord_m':'1','thickness_m':'1','material_id':'A'},
            {'r_inner_m':'1/2','r_outer_m':'1','chord_m':'1','thickness_m':'1','material_id':'B'}]},
            'result':{'status':'authored_fixture','materials':[
                {'material_id':'A','youngs_modulus_Pa':'12','density_kg_m3':'1'},
                {'material_id':'B','youngs_modulus_Pa':'12','density_kg_m3':'2'}]}}

    def test_outboard_mass_is_retained(self):
        h=science.stress_hypotheses(self.fixture())
        self.assertEqual(h['cells'][0]['N_over_Omega2_local_coefficients'][0],Q(7,8))

    def test_interface_continuity(self):
        h=science.stress_hypotheses(self.fixture());a,b=h['cells']
        self.assertEqual(science.at(a['N_over_Omega2_local_coefficients'],Q(1,2)),b['N_over_Omega2_local_coefficients'][0])

    def test_zero_free_tip_tension(self):
        h=science.stress_hypotheses(self.fixture())
        self.assertEqual(science.at(h['cells'][-1]['N_over_Omega2_local_coefficients'],Q(1,2)),0)

    def test_negative_density_refuses(self):
        f=self.fixture();f['result']['materials'][0]['density_kg_m3']='-1'
        with self.assertRaises(ValueError):science.stress_hypotheses(f)

    def test_geometry_gap_refuses(self):
        f=self.fixture();f['input']['segments'][1]['r_inner_m']='3/5'
        with self.assertRaises(ValueError):science.stress_hypotheses(f)

    def test_nonradial_negative_root_refuses(self):
        f=self.fixture();f['input']['segments'][0]['r_inner_m']='-1/2'
        with self.assertRaises(ValueError):science.stress_hypotheses(f)


if __name__=='__main__':unittest.main()
