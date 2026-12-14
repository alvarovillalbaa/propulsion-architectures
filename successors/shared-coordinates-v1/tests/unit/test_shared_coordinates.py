"""T2 authored simultaneous-coordinate controls,not physical measurements."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import model
import audit


def point(name, x, ct, cp, half=0):
    x, half = Q(x), Q(half)
    return {'id': name, 'x': x, 'a': x-half, 'b': x+half,
            'channels': {'CT': [Q(ct)]*2, 'CP': [Q(cp)]*2}}


class SharedControls(unittest.TestCase):
    def setUp(self):
        self.toy = [point('a', 0, '3/2', '3/2'), point('b', 1, 0, '3/2', '1/2'), point('c', 2, 0, 0)]

    def test_01_shared_penalty_both_shapes(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            self.assertEqual(model.optimize_order(self.toy, shape, 1)['epsilon'], Q(1, 4))

    def test_02_independent_zero_witnesses(self):
        for key, xs in [('CT', ['0', '3/2', '2']), ('CP', ['0', '1/2', '2'])]:
            ys = [p['channels'][key][0] for p in self.toy]
            self.assertGreater(audit.primal(self.toy, 'NONINCREASING_LIPSCHITZ', Q(1), Q(0), xs, {key: ys}, channels=[key]), 0)

    def test_03_mixed_channel_span(self):
        dual = model.optimize_order(self.toy, 'LIPSCHITZ', 1)['dual']
        self.assertEqual(dual['kind'], 'SPAN')
        self.assertEqual({a['channel'] for a in dual['arcs'] if a}, {'CT', 'CP'})

    def test_04_original_coordinate_certificate(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            cert = model.optimize_order(self.toy, shape, 1)
            self.assertGreater(audit.certificate(cert, self.toy, shape, Q(1))[0], 0)

    def test_05_constant_cap(self):
        cert = model.optimize_order(self.toy, 'LIPSCHITZ', 0)
        self.assertEqual(cert['epsilon'], Q(3, 4)); self.assertEqual(cert['dual']['kind'], 'CONSTANT')

    def test_06_flat_channels(self):
        pts = [point('a', 0, '-1/10', '1/5'), point('b', 1, '-1/10', '1/5')]
        cert = model.optimize_order(pts, 'LIPSCHITZ', 1)
        self.assertEqual(cert['epsilon'], 0); self.assertIsNone(cert['dual'])

    def test_07_conflicting_monotone_orders(self):
        pts = [point('a', 0, 0, 1, '1/2'), point('b', 0, 1, 0, '1/2')]
        certs = [model.optimize_order(order, 'NONINCREASING_LIPSCHITZ', 1) for order in model.orders(pts)]
        self.assertEqual([c['epsilon'] for c in certs], [Q(1, 2)]*2)

    def test_08_opposite_slopes_allowed_without_monotonicity(self):
        pts = [point('a', 0, 0, 1, '1/2'), point('b', 0, 1, 0, '1/2')]
        self.assertTrue(all(model.optimize_order(order, 'LIPSCHITZ', 1)['epsilon'] == 0 for order in model.orders(pts)))

    def test_09_topological_coverage(self):
        pts = [point('a', 0, 0, 1, '1/2'), point('b', 0, 1, 0, '1/2'), point('c', 1, 1, 1, '1/2')]
        self.assertEqual({tuple(p['id'] for p in order) for order in model.orders(pts)}, audit.all_orders(pts, 16))

    def test_10_partial_overlap_refused(self):
        with self.assertRaises(ValueError):
            model.orders([point('a', 0, 0, 0, 1), point('b', 1, 1, 1, 1)])

    def test_11_order_cap(self):
        with self.assertRaises(ValueError):
            model.orders([point(str(i), 0, i, i, '1/2') for i in range(5)])

    def test_12_rational_not_integer_lattice(self):
        pts = [point('a', 0, '1/3', 0), point('b', 1, 0, 0)]
        self.assertEqual(model.optimize_order(pts, 'LIPSCHITZ', Q(1, 6))['epsilon'], Q(1, 12))

    def test_13_signed_source_values(self):
        raw = b'J CT CP eta\n0.100 -0.0100 0.0020 0.000\n0.200 -0.0200 -0.0010 0.000\n'
        rows, pts = model.parse(raw, 'toy', 'toy')
        self.assertEqual(len(rows), 2); self.assertEqual(pts[1]['channels']['CP'][1], Q('-0.00095'))
        self.assertEqual(pts[0]['a'], Q('0.0995'))

    def test_14_decimal_grammar_refused(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.1 1e-2 0.1 0.1\n0.2 0.1 0.1 0.1\n', 'toy', 'toy')

    def test_15_source_order_refused(self):
        with self.assertRaises(ValueError):
            model.parse(b'J CT CP eta\n0.2 0.1 0.1 0.1\n0.1 0.1 0.1 0.1\n', 'toy', 'toy')

    def test_16_negative_cap_refused(self):
        with self.assertRaises(ValueError):
            model.optimize_order(self.toy, 'LIPSCHITZ', -1)

    def test_17_unknown_shape_refused(self):
        with self.assertRaises(ValueError):
            model.optimize_order(self.toy, 'UNKNOWN', 1)

    def test_18_false_shared_coordinate_refused(self):
        cert = model.optimize_order(self.toy, 'LIPSCHITZ', 1); cert['coordinates'][0] = Q(100)
        with self.assertRaises(ValueError):
            audit.certificate(cert, self.toy, 'LIPSCHITZ', Q(1))

    def test_19_false_channel_vector_refused(self):
        cert = model.optimize_order(self.toy, 'LIPSCHITZ', 1); cert['values']['CP'][1] = Q(100)
        with self.assertRaises(ValueError):
            audit.certificate(cert, self.toy, 'LIPSCHITZ', Q(1))

    def test_20_false_span_denominator_refused(self):
        cert = model.optimize_order(self.toy, 'LIPSCHITZ', 1); cert['dual']['gap_count'] += 1
        with self.assertRaises(ValueError):
            audit.certificate(cert, self.toy, 'LIPSCHITZ', Q(1))

    def test_21_monotone_floor_certificate(self):
        pts = [point('a', 0, 0, 0), point('b', 1, 1, 0)]
        cert = model.optimize_order(pts, 'NONINCREASING_LIPSCHITZ', 10)
        self.assertEqual(cert['epsilon'], Q(1, 2)); self.assertEqual(cert['dual']['kind'], 'MONOTONE_FLOOR')
        self.assertGreater(audit.certificate(cert, pts, 'NONINCREASING_LIPSCHITZ', Q(10))[0], 0)

    def test_22_worst_common_coordinate_witness(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            result = model.worst(self.toy, shape, Q(1))
            self.assertGreater(audit.primal(self.toy, shape, Q(1), result['epsilon'], result['coordinates'], result['values']), 0)

    def test_23_second_channel_dominates(self):
        pts = [point('a', 0, 0, '1/3'), point('b', 1, 0, 0)]
        cert = model.optimize_order(pts, 'NONINCREASING_LIPSCHITZ', Q(1, 6))
        self.assertEqual(cert['epsilon'], Q(1, 12)); self.assertEqual(cert['dual']['arcs'][0]['channel'], 'CP')

    def test_24_certificate_grid(self):
        for shape in ['LIPSCHITZ', 'NONINCREASING_LIPSCHITZ']:
            for cap in [Q(0), Q(1, 3), Q(2)]:
                cert = model.optimize_order(self.toy, shape, cap)
                self.assertGreater(audit.certificate(cert, self.toy, shape, cap)[0], 0)


if __name__ == '__main__':
    unittest.main()
