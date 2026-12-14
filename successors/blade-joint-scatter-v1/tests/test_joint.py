from fractions import Fraction as Q
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_joint import JointStudy, adverse


class JointScatterTest(unittest.TestCase):
    def test_adverse_corner_combines_independent_springs_and_materials(self):
        rigid, joint = adverse(Q(1, 4), Q(1, 500), Q(1, 50))
        self.assertEqual(rigid, (Q(501, 500), Q(499, 500)))
        self.assertEqual(joint, (Q(51, 200), Q(49, 200)))

    def test_reference_second_mode_uses_its_own_physical_spring(self):
        case = SimpleNamespace(alpha=Q(1), case={"stationary": {"blade": {"trial": {"elastic": "2", "theta": "1", "mass": "1"}}}},
                               moments={"blade": {2: Q(1, 2), 3: Q(1, 2)}})
        run = JointStudy({"common_rigidity_factor": ["9/10", "11/10"]}, case)
        self.assertEqual(run.beta("blade", Q(2), Q(4)), Q(1, 24))
        self.assertEqual(run.beta("blade", Q(2), Q(2)), Q(1, 12))

    def test_backoff_orders_without_assuming_stationary_threshold(self):
        card = SimpleNamespace(alpha=Q(1))
        config = {"common_rigidity_factor": ["9/10", "11/10"], "fraction_scale": 1000,
                  "maximum_joint_scatter_ppm": 500, "initial_cover_offset_ppm": 4}
        run = JointStudy(config, card)
        run.point = lambda scales, springs: {"common": "1"} if springs[0] > Q(11, 10) else None
        run.cover = lambda scales, springs: ("ordered", [{"proof": "covers"}]) if springs[0] < Q(19, 18) else ("unresolved", {"reason": "fixture"})
        residual = run.solve(0)
        self.assertEqual(residual["joint_reversal_ppm"], 101)
        self.assertLess(residual["joint_ordered_ppm"], 56)
        self.assertGreater(len(residual["unresolved"]), 0)
