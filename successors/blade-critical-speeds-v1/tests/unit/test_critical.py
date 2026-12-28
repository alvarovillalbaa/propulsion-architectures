"""T2 authored pencils, shapes and eta1/5 controls; no source-card sweep."""
from decimal import Decimal as D,localcontext,getcontext,setcontext,Inexact,ROUND_UP
from fractions import Fraction as F
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import critical,reference_solver,audit,study


class CriticalTests(unittest.TestCase):
    def test_indefinite_pencil_and_exact_midpoint(self):
        K=[{0:D(2)},{1:D(3)}];B=[{0:D(1)},{1:D(-1)}]
        start,end,brackets=critical.indexed_brackets(K,B,D(8))
        self.assertEqual((start,end),(0,1));self.assertEqual(len(brackets),1)
        self.assertLessEqual(brackets[0][0],2);self.assertGreaterEqual(brackets[0][1],2)

    def test_repeated_root_count_is_multiplicity(self):
        K=[{0:D(2)},{1:D(2)}];B=[{0:D(1)},{1:D(1)}]
        _,end,brackets=critical.indexed_brackets(K,B,D(8));self.assertEqual(end,2)
        self.assertTrue(all(a<=2<=b and (na,nb)==(0,2) for a,b,na,nb in brackets))

    def test_singular_cap_is_refused(self):
        with self.assertRaises(ArithmeticError):critical.indexed_brackets([{0:D(2)}],[{0:D(1)}],D(2))

    def test_two_independent_bases_and_nested_roots(self):
        ref=reference_solver.spectrum(F(1,5),F(70),12,2,F(1));previous=None
        for n in (2,4,8):
            result=critical.solve('.2','70',n,2,'1')
            self.assertEqual(len(result['roots']),len(ref['roots']))
            if previous is not None:self.assertLessEqual(D(result['roots'][0]['kappa']),previous)
            previous=D(result['roots'][0]['kappa'])
        with localcontext(critical.context()):self.assertLess(abs(previous-ref['roots'][0]['kappa'])/ref['roots'][0]['kappa'],D('.002'))

    def test_zero_hub_one_P_no_crossing_control(self):
        self.assertEqual(critical.solve('0','70',4,1,'1')['roots'],[])
        ref=reference_solver.spectrum(F(0),F(70),8,1,F(1));self.assertEqual(ref['roots'],[])
        self.assertTrue(all(x<0 for x in ref['all_mu_descending']))

    def test_quadratic_overlaps_and_energy(self):
        with localcontext(critical.context()):
            n=4;v=[]
            for i in range(n+1):s=D(i)/n;v.extend((s*s,2*s))
            a,b=critical.overlaps(v,n);self.assertLess(abs(a-D(1)/3),D('1e-70'));self.assertEqual(b,D('.5'))
            r=audit.reconstruct(v,n,D('.2'),D(1),2)
            self.assertLess(abs(r['mass_norm']-D(1)/5),D('1e-70'));self.assertLess(abs(r['bending_form']-4),D('1e-70'))
            self.assertLess(abs(r['geometric_form_unit_kappa']-D(1)/3),D('1e-70'))

    def test_dimensional_speed_scaling(self):
        a=critical.solve('.2','70',4,2,'1');b=critical.solve('.2','70',4,2,'2')
        self.assertEqual(a['roots'][0]['kappa'],b['roots'][0]['kappa'])
        with localcontext(critical.context()):self.assertLess(abs(2*D(a['roots'][0]['rpm'])-D(b['roots'][0]['rpm'])),D('1e-45'))

    def test_private_context(self):
        expected=critical.solve('.2','70',2,2,'1');old=getcontext().copy()
        try:
            getcontext().prec=8;getcontext().rounding=ROUND_UP;getcontext().traps[Inexact]=True
            self.assertEqual(critical.solve('.2','70',2,2,'1'),expected);self.assertEqual(getcontext().prec,8)
        finally:setcontext(old)

    def test_rejected_domains(self):
        for h in (0,4,True):
            with self.assertRaises(ValueError):critical.solve('.2','70',4,h,'1')
        with self.assertRaises(ValueError):critical.solve('.2','-1',4,2,'1')
        with self.assertRaises(ValueError):critical.solve('.2','70',4,2,'0')

    def test_source_admission_and_strict_json(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):study.load(raw)
        card,p,prior=study.sources();self.assertEqual(p['scheduled_FE_cases'],9);self.assertEqual(prior['scheduled_cases'],13)


if __name__=='__main__':unittest.main()
