import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run_reading import refine, tile_upper


class Fixture:
    l = u = Q(1)
    material = Q(0)

    def band(self,width):
        return Q(0),Q(width)

    def frequency(self,profile,s,t,speed):
        f = (Q(12),6+4*t+speed,Q(4))[profile]
        return {"Hz":(f,f)}

    def compare_middle(self,s,t,speeds,a,c):
        lo,hi = speeds
        x,y = self.frequency(1,s,t,lo),self.frequency(1,s,t,hi)
        gaps = a["Hz"][0]-y["Hz"][1],x["Hz"][0]-c["Hz"][1]
        return min(gaps)>0,{"middle":(s,t),"at_low_speed":x,"at_high_speed":y,"gap_lower_Hz":gaps}


class ReadingBudgetTests(unittest.TestCase):
    def test_outer_combination_tightens_independent_corner_bounds(self):
        self.assertEqual(tile_upper(Q(10),Q(2),Q(1),Q(1),Q(4),Q(8)), Q(2))

    def test_signed_critical_halfwidth_matches_balanced_middle(self):
        plan = {"target_error_width_Hz":"1/100","maximum_diagonal_probes":12,"maximum_middle_splits":20}
        for width,expected in [(0,Q(2)),(2,Q(3,2)),(10,Q(-2))]:
            r = refine(plan,Fixture(),width)
            lo,hi = r["signed_error_halfwidth_Hz"]
            self.assertLessEqual(lo,expected)
            self.assertGreaterEqual(hi,expected)
            self.assertEqual(r["zero_additive_status"],"attainable" if expected>0 else "excluded")


if __name__=="__main__":
    unittest.main()
