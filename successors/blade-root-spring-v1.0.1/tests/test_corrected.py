from fractions import Fraction as Q
import unittest

from run_corrected import numeric_points


class PointKeyTests(unittest.TestCase):
    def test_all_exact_rpm_keys_and_frozen_record(self):
        record = {"points":[{"rpm":["0","0"],"profiles":{"fixture":[2,4]}},
                           {"rpm":["1500","1500"],"profiles":{"fixture":[7,9]}}],
                  "bands":[]}
        patched = numeric_points(record)
        keyed = {r["rpm"][0]:r["profiles"] for r in patched["points"]}
        self.assertEqual(keyed[0],{"fixture":[2,4]})
        self.assertEqual(keyed[1500],{"fixture":[7,9]})
        self.assertEqual(patched["points"][1]["rpm"],[Q(1500),Q(1500)])
        self.assertEqual(record["points"][0]["rpm"],["0","0"])


if __name__=="__main__":
    unittest.main()
