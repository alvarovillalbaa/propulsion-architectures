"""T2 authored finite-function fixtures; zero physical data in controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import model
import audit


def point(name, x, y, width=0):
    return {'id': name, 'x': Q(x), 'lower': Q(y)-Q(width), 'upper': Q(y)+Q(width)}


class CompatibilityControls(unittest.TestCase):
    def setUp(self):
        self.falling = [point('a', 0, 1), point('b', 1, 0)]

    def test_01_exact_constant_error(self):
        self.assertEqual(model.optimum(model.constraints(self.falling, 'LIPSCHITZ'), 0)[0], Q(1, 2))

    def test_02_falling_slope_budget(self):
        self.assertEqual(model.minimum_slope(model.constraints(self.falling, 'LIPSCHITZ'), Q(1, 4))['minimum_L'], Q(1, 2))

    def test_03_signed_coefficients_retained(self):
        pts = [point('a', 0, '-1/10'), point('b', 1, '-1/5')]
        self.assertEqual(model.optimum(model.constraints(pts, 'LIPSCHITZ'), Q(1, 10))[0], 0)

    def test_04_duplicate_coordinate_obstruction(self):
        lines = model.constraints([point('a', 0, 0), point('b', 0, 1)], 'LIPSCHITZ')
        self.assertEqual(model.optimum(lines, 100)[0], Q(1, 2))
        self.assertEqual(model.minimum_slope(lines, 0)['status'], 'IMPOSSIBLE_FOR_ANY_L')

    def test_05_monotone_rejects_rise(self):
        pts = [point('a', 0, 0), point('b', 1, 1)]
        self.assertEqual(model.optimum(model.constraints(pts, 'NONINCREASING_LIPSCHITZ'), 100)[0], Q(1, 2))

    def test_06_unrestricted_admits_rise(self):
        pts = [point('a', 0, 0), point('b', 1, 1)]
        self.assertEqual(model.optimum(model.constraints(pts, 'LIPSCHITZ'), 1)[0], 0)

    def test_07_printing_boxes(self):
        raw = b'J CT CP eta\n0.100 0.0100 -0.0020 0.000\n0.200 -0.0100 0.0010 0.000\n'
        rows, pts = model.parse(raw, 'toy', 'toy')
        self.assertEqual(len(rows), 2)
        self.assertEqual(pts[0]['lower'], Q('0.00995'))
        self.assertEqual(pts[1]['upper'], Q('-0.00195'))

    def test_08_header_refusal(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CP CT eta\n', 'x', 'x')

    def test_09_nondecimal_refusal(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.1 1e-2 0.1 0.1\n0.2 0.1 0.1 0.1\n', 'x', 'x')

    def test_10_coordinate_order_refusal(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.2 0.1 0.1 0.1\n0.1 0.1 0.1 0.1\n', 'x', 'x')

    def test_11_three_piece_exact_hull(self):
        lines = [{'a': Q(1), 'b': Q(-2), 'witness': ['a', 'b']}, {'a': Q(3, 5), 'b': Q(-1, 2), 'witness': ['b', 'c']}, {'a': Q(0), 'b': Q(0), 'witness': None}]
        curve = model.hull(lines)
        self.assertEqual([r['L_lo'] for r in curve], [Q(0), Q(4, 15), Q(6, 5)])
        self.assertIsNone(curve[-1]['L_hi'])

    def test_12_parallel_dominance(self):
        lines = [{'a': Q(1), 'b': Q(0), 'witness': ['a', 'b']}, {'a': Q(2), 'b': Q(0), 'witness': ['b', 'c']}]
        self.assertEqual(model.hull(lines)[0]['a'], 2)

    def test_13_primal_both_shapes(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            vals = model.primal(self.falling, shape, Q(1, 2), Q(1, 4))
            self.assertEqual(vals, [Q(3, 4), Q(1, 4)])
            self.assertTrue(audit.primal(self.falling, shape, Q(1, 2), Q(1, 4), list(map(str, vals))))

    def test_14_path_infeasibility(self):
        self.assertIsNone(audit.propagated(self.falling, 'LIPSCHITZ', Q(1, 2), Q(1, 8)))

    def test_15_path_duplicate_intersection(self):
        pts = [point('a', 0, 0), point('b', 0, 1)]
        self.assertEqual(audit.propagated(pts, 'LIPSCHITZ', 0, Q(1, 2)), [Q(1, 2)]*2)

    def test_16_budget_domains(self):
        with self.assertRaises(ValueError):
            model.minimum_slope([], -1)
        with self.assertRaises(ValueError):
            model.optimum([], -1)

    def test_17_shape_refusal(self):
        with self.assertRaises(ValueError):
            model.distance(Q(0), Q(1), 'unknown')

    def test_18_pooling_extra(self):
        low = [point('a', 0, 0), point('b', 1, 0)]
        high = [point('c', 0, '1/10'), point('d', 1, '1/10')]
        for pts in [low, high]:
            self.assertEqual(model.optimum(model.constraints(pts, 'LIPSCHITZ'), 1)[0], 0)
        self.assertEqual(model.optimum(model.constraints(low+high, 'LIPSCHITZ'), 1)[0], Q(1, 20))

    def test_19_nonzero_asymptote(self):
        curve = model.hull(model.constraints([point('a', 0, 0), point('b', 1, 1)], 'NONINCREASING_LIPSCHITZ'))
        self.assertEqual((curve[-1]['a'], curve[-1]['b']), (Q(1, 2), Q(0)))

    def test_20_false_primal_refused(self):
        with self.assertRaises(ValueError):
            audit.primal(self.falling, 'LIPSCHITZ', 0, 0, ['1', '0'])


if __name__ == '__main__':
    unittest.main()
