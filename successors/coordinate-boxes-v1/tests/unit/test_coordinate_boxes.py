"""T2 authored geometry/graph controls, never source or metrology evidence."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import model
import audit


def point(name, x, y, half=0):
    x, y, half = Q(x), Q(y), Q(half)
    return {'id': name, 'x': x, 'a': x-half, 'b': x+half, 'lower': y, 'upper': y}


class CoordinateControls(unittest.TestCase):
    def setUp(self):
        self.triple = [point('a', 0, 0, '1/2'), point('b', 1, 2, '1/2'), point('c', 2, 0, '1/2')]

    def test_01_joint_counterexample(self):
        result = model.optimize_order(self.triple, 'LIPSCHITZ', 1)
        self.assertEqual(result['epsilon'], Q(1, 4))
        self.assertEqual(model.pair_optimum(self.triple, 'LIPSCHITZ', Q(1), 'optimistic')[0], 0)

    def test_02_original_coordinate_audit(self):
        result = model.optimize_order(self.triple, 'LIPSCHITZ', 1)
        n, m = audit.order_certificate(result, self.triple, 'LIPSCHITZ', Q(1), 256)
        self.assertGreater(n, 0); self.assertGreater(m, 0)

    def test_03_constant_cap(self):
        result = model.optimize_order(self.triple, 'LIPSCHITZ', 0)
        self.assertEqual(result['epsilon'], 1)
        self.assertEqual(len(set(result['values'])), 1)

    def test_04_fixed_coordinate_limit(self):
        pts = [point('a', 0, 0), point('b', 1, 1)]
        self.assertEqual(model.optimize_order(pts, 'LIPSCHITZ', Q(1, 2))['epsilon'], Q(1, 4))

    def test_05_monotone_rise_refused_at_zero_allowance(self):
        pts = [point('a', 0, 0), point('b', 1, 1)]
        result = model.optimize_order(pts, 'NONINCREASING_LIPSCHITZ', 100)
        self.assertEqual(result['epsilon'], Q(1, 2))

    def test_06_equal_center_order_changes_matter(self):
        pts = [point('a', 0, 0, '1/2'), point('b', 0, 1, '1/2')]
        results = [model.optimize_order(order, 'NONINCREASING_LIPSCHITZ', 1) for order in model.orders(pts)]
        self.assertEqual(sorted(r['epsilon'] for r in results), [Q(0), Q(1, 2)])

    def test_07_complete_topological_orders(self):
        pts = [point('a', 0, 0, '1/2'), point('b', 0, 1, '1/2'), point('c', 1, 2, '1/2')]
        primary = {tuple(p['id'] for p in order) for order in model.orders(pts)}
        self.assertEqual(primary, audit.all_orders(pts, 16))

    def test_08_order_cap(self):
        with self.assertRaises(ValueError):
            model.orders([point(str(k), 0, k, '1/2') for k in range(5)])

    def test_09_partial_overlap_refusal(self):
        with self.assertRaises(ValueError):
            model.orders([point('a', 0, 0, 1), point('b', 1, 1, 1)])

    def test_10_unequal_same_center_boxes_refusal(self):
        with self.assertRaises(ValueError):
            model.orders([point('a', 0, 0, 1), point('b', 0, 1, '1/2')])

    def test_11_signed_coefficients(self):
        pts = [point('a', 0, '-1/10'), point('b', 1, '-1/5')]
        self.assertEqual(model.optimize_order(pts, 'NONINCREASING_LIPSCHITZ', Q(1, 10))['epsilon'], 0)

    def test_12_printing_intervals(self):
        raw = b'J CT CP eta\n0.100 0.0100 -0.0020 0.000\n0.200 -0.0100 0.0010 0.000\n'
        rows, pts = model.parse(raw, 'toy', 'toy')
        self.assertEqual(len(rows), 2)
        self.assertEqual((pts[0]['a'], pts[0]['b']), (Q('0.0995'), Q('0.1005')))
        self.assertEqual(pts[1]['upper'], Q('-0.00195'))

    def test_13_decimal_grammar_refusal(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.1 1e-2 0.1 0.1\n0.2 0.1 0.1 0.1\n', 'toy', 'toy')

    def test_14_zero_optimum_needs_no_cycle(self):
        result = model.optimize_order([point('a', 0, 0), point('b', 1, 1)], 'LIPSCHITZ', 1)
        self.assertEqual(result['epsilon'], 0); self.assertIsNone(result['dual_cycle'])

    def test_15_negative_slope_refusal(self):
        with self.assertRaises(ValueError):
            model.optimize_order(self.triple, 'LIPSCHITZ', -1)

    def test_16_graph_positive_slope_gate(self):
        with self.assertRaises(ValueError):
            model.graph(self.triple, 'LIPSCHITZ', 0)

    def test_17_coherent_graph(self):
        labels, edges = model.graph(self.triple, 'LIPSCHITZ', Q(1))
        found = set(edges)
        self.assertEqual(len(labels), 12)
        for s, t, a, b in edges:
            self.assertIn((t ^ 1, s ^ 1, a, b), found)

    def test_18_false_coordinate_refused(self):
        result = model.optimize_order(self.triple, 'LIPSCHITZ', 1)
        result['coordinates'][0] = Q(-100)
        with self.assertRaises(ValueError):
            audit.order_certificate(result, self.triple, 'LIPSCHITZ', Q(1), 256)

    def test_19_false_cycle_refused(self):
        result = model.optimize_order(self.triple, 'LIPSCHITZ', 1)
        result['dual_cycle'][0][2] += 1
        with self.assertRaises(ValueError):
            audit.order_certificate(result, self.triple, 'LIPSCHITZ', Q(1), 256)

    def test_20_worst_quantifier_witness(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            epsilon, witness, xs, ys = model.worst_witness(self.triple, shape, Q(1))
            self.assertTrue(witness)
            self.assertGreater(audit.original_primal(self.triple, shape, Q(1), epsilon, xs, ys), 0)

    def test_21_rational_not_integer_lattice(self):
        pts = [point('a', 0, 0), point('b', 1, '1/3')]
        result = model.optimize_order(pts, 'LIPSCHITZ', Q(1, 6))
        self.assertEqual(result['epsilon'], Q(1, 12))

    def test_22_source_order_refusal(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.2 0.1 0.1 0.1\n0.1 0.1 0.1 0.1\n', 'toy', 'toy')

    def test_23_unknown_shape_refusal(self):
        with self.assertRaises(ValueError):
            model.distance(Q(0), Q(1), 'unknown')

    def test_24_both_shape_certificate_grid(self):
        pts = [point('a', 0, 2, '1/4'), point('b', 1, 1, '1/4'), point('c', 2, 0, '1/4')]
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            for cap in [Q(0), Q(1, 3), Q(2)]:
                result = model.optimize_order(pts, shape, cap)
                self.assertGreater(audit.order_certificate(result, pts, shape, cap, 256)[0], 0)


if __name__ == '__main__':
    unittest.main()
