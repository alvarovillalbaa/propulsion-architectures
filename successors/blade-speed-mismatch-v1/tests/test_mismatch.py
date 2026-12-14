from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run_mismatch import Compare


class Fixture(Compare):
    def __init__(self):
        self.plan = {"width_scale_per_rpm":1000,"speed_domain_rpm":[0,3000],
                     "diagonal_bisections":8,"middle_tile_budget":24,"middle_depth_budget":7}
        self.nominal = self.material = Q(0)
        self.l = self.u = Q(1)
        self.error = Q(3,4)

    def frequency(self,profile,s,t,speed):
        value = (Q(11),9+2*t+speed/2,Q(9))[profile]
        return {"Hz":(value,value)}


class MismatchTests(unittest.TestCase):
    def test_one_middle_blade_must_pass_both_gaps(self):
        model = Fixture()
        self.assertEqual(model.probe(0)[0],"attainable")
        status, proof = model.probe(1000)
        self.assertEqual((status,proof["kind"]),("excluded","middle_cover"))
        self.assertTrue(all(min(tile["gap_upper_Hz"])<=model.error for tile in proof["tiles"]))
