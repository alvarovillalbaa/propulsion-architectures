"""T1 exact rules and T2 authored in-memory operator fixtures."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import geometry
import study
import audit
from inherited import I,Influence,primary_api,secondary_api


class RulesT1(unittest.TestCase):
    data_tier='T1'
    def test_exact_endpoints(self):
        p=geometry.points(Q(1,5),Q(7,5),8);self.assertEqual((p[0],p[-1]),(Q(1,5),Q(7,5)))
    def test_positive_cells(self):
        p=geometry.points(Q(0),Q(1),16);self.assertTrue(all(b>a for a,b in zip(p,p[1:])))
    def test_outboard_clustering(self):
        p=geometry.points(Q(0),Q(1),8);self.assertGreater(p[1]-p[0],p[-1]-p[-2])
    def test_exact_doubling_nesting(self):
        a=geometry.points(Q(0),Q(9,20),8);b=geometry.points(Q(0),Q(9,20),16)
        self.assertEqual(a,b[::2])
    def test_invalid_mesh_domain(self):
        for a,b,n in [(Q(-1),Q(1),8),(Q(1),Q(1),8),(Q(0),Q(1),0)]:
            with self.assertRaises(ValueError):geometry.points(a,b,n)
    def test_intersection_uses_both_certificates(self):self.assertEqual(geometry.intersect(['0','2'],['1','3']),['1','2'])
    def test_intersection_is_commutative(self):self.assertEqual(geometry.intersect(['0','2'],['1','3']),geometry.intersect(['1','3'],['0','2']))
    def test_intersection_is_idempotent(self):self.assertEqual(geometry.intersect(['1/3','2/3'],['1/3','2/3']),['1/3','2/3'])
    def test_empty_intersection_refuses(self):
        with self.assertRaises(ValueError):geometry.intersect(['0','1'],['2','3'])
    def test_exact_one_percent_boundary(self):self.assertEqual(geometry.width_status(['199/200','201/200']),'WITHIN_NUMERICAL_WIDTH_TARGET')
    def test_above_one_percent_retained(self):self.assertEqual(geometry.width_status(['99/100','101/100']),'UNRESOLVED_NUMERICAL_WIDTH')
    def test_zero_normalization_floor(self):self.assertEqual(geometry.width_status(['0','1/100000000000000']),'WITHIN_NUMERICAL_WIDTH_TARGET')
    def test_reversed_width_refuses(self):
        with self.assertRaises(ValueError):geometry.width(['2','1'])
    def test_all_endpoints_required(self):
        rows=[{'status':'CERTIFIED_ENDPOINTS','minimum_width_status':'WITHIN_NUMERICAL_WIDTH_TARGET','maximum_width_status':'UNRESOLVED_NUMERICAL_WIDTH'}]
        self.assertEqual(geometry.unresolved(rows),1)
    def test_outside_label_does_not_remove_target(self):
        rows=[{'status':'CERTIFIED_ENDPOINTS','inherited_domain_status':'outside_declared_1D_domain','minimum_width_status':'UNRESOLVED_NUMERICAL_WIDTH','maximum_width_status':'UNRESOLVED_NUMERICAL_WIDTH'}]
        self.assertEqual(geometry.unresolved(rows),2)


class CardsT2(unittest.TestCase):
    data_tier='T2'
    def hypotheses(self):
        h={'root_radius_m':'0','cells':[{'a_m':'0','b_m':'1','EI_N_m2':'1','mass_per_length_kg_m':'1','N_over_Omega2_local_coefficients':['1/2','0','-1/2']}]}
        return {'A':h,'B':h}
    def test_loads_do_not_split_identical_operator_card(self):self.assertEqual(len(study.groups([{'case':'A'},{'case':'B'}],self.hypotheses())),1)
    def test_independent_graded_coordinates_and_mass(self):
        source={'sections':[{'a':'0','b':'1','EI':'1'}]};h=self.hypotheses()['A']
        case={'origin':Q(0),'sections':[{'a':Q(0),'b':Q(1),'EI':Q(1),'mass':Q(1)}]}
        for upper in (False,True):self.assertEqual(study.graded_grid(source,h,10,8,upper,Q(3)),audit.direct_grid(case,10,8,upper,Q(3)))
    def test_pinned_solvers_on_graded_constant_tension(self):
        p=geometry.points(Q(0),Q(1),8);cells=[{'a':a,'b':b,'EI':Q(1),'N':Q(1)} for a,b in zip(p,p[1:])]
        left=primary_api().solve(cells);right=secondary_api().reverse_solve(cells);secondary_api().check_nodes(cells,left,right)
    def test_graded_zero_tension_analytic_tip(self):
        p=geometry.points(Q(0),Q(1),8);cells=[{'a':a,'b':b,'EI':Q(1),'N':Q(0)} for a,b in zip(p,p[1:])]
        x=Influence(cells,primary_api().solve(cells)).value(Q(1))
        self.assertTrue(Q(x.lo)<=Q(1,3)<=Q(x.hi))
    def test_primary_and_reverse_implementations_are_distinct(self):self.assertNotEqual(primary_api().solve.__code__.co_code,secondary_api().reverse_solve.__code__.co_code)


if __name__=='__main__':unittest.main()
