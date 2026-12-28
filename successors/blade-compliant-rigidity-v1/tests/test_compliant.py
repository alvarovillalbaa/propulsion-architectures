from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compliant import at_spring, endpoints, find_bracket, order_margin, trial_family
from run_compliant import defect, ritz


class CompliantTests(unittest.TestCase):
    def test_exact_cubic_interpolation_in_inverse_spring_norm(self):
        def exact(cells, theta, g, t, multiply):
            return {"elastic": 2 + t * theta**2, "geometric": Q(3), "mass": Q(7),
                    "numerator": [3*t*t + t + 2/t, t + 1/t, 5 + 4/t]}

        row = {"theta": "1/2", "g": ["1"], **exact((), Q(1, 2), (), Q(5), None)}
        family = trial_family((), row, Q(5), exact, None)
        for t in (Q(1, 6), Q(7, 3), Q(500, 101)):
            observed = at_spring(family, t)
            expected = exact((), Q(1, 2), (), t, None)
            self.assertEqual({k: observed[k] for k in expected}, expected)

    def test_frequency_returns_to_common_units(self):
        row = {"elastic": Q(3), "mass": Q(4), "geometric": Q(2), "numerator": [Q(0)]*3}
        self.assertEqual(endpoints(row, Q(1, 100), Q(2), Q(5), ritz, defect), (4, 4))
        reference = row | {"elastic": Q(7)}
        self.assertEqual(order_margin((row, reference), (Q(0), Q(0)), (Q(2), Q(1)),
                                      (Q(0), Q(10)), ritz, defect), Q(1, 4))

    def test_bracket_keeps_unresolved_interior(self):
        def probe(value):
            return "ordered" if value <= 11 else "reversed" if value >= 15 else "unresolved"
        self.assertEqual(find_bracket(probe, 30), (11, 15))
        self.assertEqual(find_bracket(lambda x: "ordered", 30), (30, None))


if __name__ == "__main__":
    unittest.main()
