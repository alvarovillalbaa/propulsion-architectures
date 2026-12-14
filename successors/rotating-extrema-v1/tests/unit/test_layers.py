"""T1 identities and T2 authored interval BVP fixtures."""
from decimal import Context,Inexact,localcontext
from fractions import Fraction as Q
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from analytic import I,Influence,dtn,positive_series
import solver
import audit


def contains(interval,value):return Q(interval.lo)<=Q(value)<=Q(interval.hi)
def cells(n,potential):return [{'a':Q(j,n),'b':Q(j+1,n),'EI':Q(1),'N':Q(potential)} for j in range(n)]
def kernel(n,potential):
    c=cells(n,potential);return Influence(c,solver.solve(c))


class IdentitiesT1(unittest.TestCase):
    data_tier='T1'
    def test_directed_third(self):self.assertTrue(contains(I(Q(1,3)),Q(1,3)))
    def test_interval_sign_products(self):
        a=I.bounds('-2','3')*I.bounds('4','5');self.assertEqual(a.dump(),['-10','15'])
    def test_division_zero_refuses(self):
        with self.assertRaises(ValueError):I(1)/I.bounds('-1','1')
    def test_reversed_interval_refuses(self):
        with self.assertRaises(ValueError):I.bounds('2','1')
    def test_positive_series_at_zero(self):
        for shift,expected in [(0,Q(1)),(1,Q(1)),(2,Q(1,2))]:self.assertTrue(contains(positive_series(I(0),shift),expected))
    def test_uncontracted_tail_refuses(self):
        with self.assertRaises(ValueError):positive_series(I(10**9),0)
    def test_zero_tension_layer(self):
        a,b,f=dtn(Q(3),Q(0),Q(2));self.assertEqual(a.dump(),b.dump());self.assertTrue(contains(a,Q(3,2)));self.assertTrue(contains(f,Q(1)))
    def test_dtn_force_identity(self):
        for N in [Q(1),Q(10),Q(100)]:
            a,b,f=dtn(Q(1),N,Q(1,4));self.assertTrue(contains(a-b-N*f,0))
    def test_zero_tension_unit_tip(self):self.assertTrue(contains(kernel(4,0).value(Q(1)),Q(1,3)))
    def test_zero_tension_uniform_load(self):
        load=[{'a':Q(0),'b':Q(1),'q0':Q(1),'q1':Q(1)}]
        self.assertTrue(contains(kernel(4,0).functional(load),Q(1,8)))
    def test_constant_tension_closed_tip(self):
        k=kernel(4,1);expected=1-math.tanh(1)
        self.assertLess(abs(float(k.value(Q(1)).lo)-expected),1e-14)
    def test_zero_tension_nodes_exact(self):
        c=cells(4,0);u=solver.solve(c)
        for j,x in enumerate(u):
            t=Q(j,4);self.assertTrue(contains(x,t-t*t/2))


class FixturesT2(unittest.TestCase):
    data_tier='T2'
    def test_layer_partition_invariance(self):
        a,b=kernel(2,1).value(Q(1)),kernel(8,1).value(Q(1))
        self.assertTrue(max(a.lo,b.lo)<=min(a.hi,b.hi))
    def test_context_isolation(self):
        with localcontext(Context(prec=3,traps=[Inexact])):result=dtn(Q(7),Q(3),Q(1,5))
        self.assertGreater(result[0].lo,0)
    def test_tension_order(self):
        self.assertLess(kernel(4,2).value(Q(1)).hi,kernel(4,1).value(Q(1)).lo)
    def test_empty_load_zero(self):self.assertEqual(kernel(2,1).functional([]).dump(),['0','0'])
    def test_relaxed_atom_endpoints(self):
        source={'body':[],'aerodynamic_force_N':'1','sections':[{'b':'1'}]}
        slot={'status':'SHARP_UNATTAINED_DENSITY_LIMITS','centroid_m':'1/2'}
        a,b=solver.score(kernel(4,0),source,slot)
        self.assertTrue(contains(a,Q(5,48)));self.assertTrue(contains(b,Q(1,6)))
    def test_capped_load_integral(self):
        k=kernel(4,0);load=[{'a':Q(1,4),'b':Q(3,4),'q0':Q(2),'q1':Q(2)}]
        primitive=lambda x:x**3/6-x**4/24
        self.assertTrue(contains(k.functional(load),2*(primitive(Q(3,4))-primitive(Q(1,4)))))
    def test_bad_layer_parameters(self):
        for EI,N,h in [(Q(0),Q(1),Q(1)),(Q(1),Q(-1),Q(1)),(Q(1),Q(1),Q(0))]:
            with self.assertRaises(ValueError):dtn(EI,N,h)
    def test_published_padding_covers_interval(self):
        low,high=map(Q,solver.published('0.1234567890123','0.1234567890124'))
        self.assertLess(low,Q('0.1234567890123'));self.assertGreater(high,Q('0.1234567890124'))
    def test_opposite_elimination_constant_tension(self):
        c=cells(8,3);a,b=solver.solve(c),audit.reverse_solve(c)
        audit.check_nodes(c,a,b)
    def test_opposite_elimination_stiffness_step(self):
        c=cells(8,2)
        for s in c[4:]:s['EI']=Q(1,64)
        audit.check_nodes(c,solver.solve(c),audit.reverse_solve(c))
    def test_secondary_static_polynomial(self):
        sections=[{'a':Q(0),'b':Q(1),'EI':Q(1)}]
        load=[{'a':Q(0),'b':Q(1),'q0':Q(0),'q1':Q(2)}]
        self.assertEqual(audit.static_value(sections,load),(Q(11,60),Q(1),Q(2,3)))


if __name__=='__main__':unittest.main()
