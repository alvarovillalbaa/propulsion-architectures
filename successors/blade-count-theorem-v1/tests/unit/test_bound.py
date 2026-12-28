"""T2 exact arithmetic identities and distinct conditional examples; not proof by sampling."""
from fractions import Fraction as F
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]));import prove


class BoundTests(unittest.TestCase):
    def test_machin_tangent_identity_and_pi_enclosure(self):
        t=F(1,5);twice=2*t/(1-t*t);four=2*twice/(1-twice*twice)
        self.assertEqual((four-F(1,239))/(1+four/F(239)),1)
        lo,hi=prove.pi_bounds();self.assertTrue(F(157,50)<lo<hi<F(22,7))

    def test_conditional_guards_are_not_unconditional(self):
        ok,_=prove.guards(F(1,5),F(10));self.assertTrue(all(ok.values()))
        small,_=prove.guards(F(1,5),F(1));self.assertFalse(small['2P_trial_negative'])
        large,_=prove.guards(F(1,5),F(100));self.assertFalse(large['higher_modes_excluded'])

    def test_directed_square_root_bounds(self):
        for x in (F(0),F(1),F(2),F(9,4),F(123456789,97)):
            lo,hi=prove.sqrt_bounds(x);self.assertTrue(lo*lo<=x<=hi*hi);self.assertLessEqual(hi-lo,F(1,10**6))

    def test_weighted_identity_on_authored_polynomials(self):
        def mul(a,b):
            out=[F(0)]*(len(a)+len(b)-1)
            for i,x in enumerate(a):
                for j,y in enumerate(b):out[i+j]+=x*y
            return out
        integral=lambda p:sum((v/F(i+1) for i,v in enumerate(p)),F(0))
        derivative=lambda p:[i*p[i] for i in range(1,len(p))] or [F(0)]
        q=[F(1,2),F(0),F(-1,2)]
        for y in ([F(0),F(1)],[F(0),F(3),F(-2),F(1,7)]):
            phi=[F(0),*y];d=derivative(phi);dy=derivative(y)
            left=integral(mul(q,mul(d,d)))-integral(mul(phi,phi))
            right=integral(mul(q,[F(0),F(0),*mul(dy,dy)]));self.assertEqual(left,right);self.assertGreaterEqual(left,0)

    def test_source_and_json(self):
        self.assertGreaterEqual(len(prove.sources()['files']),6)
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):prove.load(raw)


if __name__=='__main__':unittest.main()
