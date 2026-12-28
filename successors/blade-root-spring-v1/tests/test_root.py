from fractions import Fraction as Q
import unittest

from audit_root import local
from lineage import beam
from root_model import forms, matrices


def multiply(a,b):
    y=[Q(0)]*(len(a)+len(b)-1)
    for i,u in enumerate(a):
        for j,v in enumerate(b):
            y[i+j]+=u*v
    return y


class SpringTests(unittest.TestCase):
    def test_rigid_tilt_fixture(self):
        cells=beam.density_and_tension([(Q(0),Q(1),Q(1))],Q(0))
        got=forms(cells,Q(1),[Q(0)],Q(2),multiply)
        self.assertEqual([got[k] for k in ("elastic","mass","geometric")],[2,Q(1,3),Q(1,3)])
        b,c=matrices([[Q(1)]],cells,multiply)
        self.assertEqual((b[0][0],c[0][0]),(Q(1,3),Q(1,3)))

    def test_piecewise_independent_forms(self):
        profile=[(Q(0),Q(2,5),Q(1)),(Q(2,5),Q(1),Q(7,5))]
        eta=Q(1,9)
        cells=beam.density_and_tension(profile,eta)
        g=[Q(1),Q(4,11),Q(-3,4)]
        for angle in (Q(0),Q(1),Q(-1,7)):
            row=forms(cells,angle,g,Q(13),multiply)
            self.assertEqual(tuple(row[k] for k in ("elastic","mass","geometric","numerator")),
                             local(cells,eta,angle,g,Q(13)))

    def test_nested_clamped_trial_forms(self):
        cells=beam.density_and_tension([(Q(0),Q(1),Q(6,5))],Q(1,9))
        g=[Q(1),Q(-1),Q(4,9)]
        clamped=beam.exact_trial(cells,g,multiply)
        sprung=forms(cells,Q(0),g,Q(16),multiply)
        self.assertEqual(sprung["elastic"],clamped["bending"])
        for label in ("mass","geometric"):
            self.assertEqual(sprung[label],clamped[label])


if __name__=="__main__":
    unittest.main()
