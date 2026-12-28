"""Exposed algebra and source grammar fixtures; no selected raw table is read."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model
import audit
import record


def rows(points): return [{'x': Q(x), 'y': Q(y)} for x, y in points]
def geometry(points): return {'rows': rows(points)}


class Geometry(unittest.TestCase):
    def test_constant_moments(self):
        result = model.compare(geometry([(0, 2), (1, 2)]), geometry([(0, 3), (1, 3)]), 'fixture')
        self.assertEqual(result['moments']['uiuc'], [Q(2, k+1) for k in range(4)])
        self.assertEqual(result['absolute_integral'], 1); self.assertEqual(result['mean_square_difference'], 1)

    def test_crossing_cancellation(self):
        r = model.compare(geometry([(0, 1), (1, 1)]), geometry([(0, Q(1, 2)), (1, Q(3, 2))]), 'fixture')
        self.assertEqual(r['signed_integral'], 0); self.assertEqual(r['absolute_integral'], Q(1, 4))
        self.assertEqual(r['mean_square_difference'], Q(1, 12)); self.assertEqual(r['cells'][0]['interior_zero'], Q(1, 2))
        self.assertFalse(r['serialized_profiles_identical'])

    def test_compatibility_radius(self):
        r = model.compare(geometry([(0, 1), (1, 1)]), geometry([(0, 2), (1, 2)]), 'fixture')
        self.assertEqual(r['minimum_combined_uniform_allowance'], 1)
        self.assertEqual(r['minimum_equal_per_source_allowance'], Q(1, 2))

    def test_identical_redundant_knots(self):
        r = model.compare(geometry([(0, 1), (1, 2)]), geometry([(0, 1), (Q(1, 2), Q(3, 2)), (1, 2)]), 'fixture')
        self.assertTrue(r['serialized_profiles_identical']); self.assertEqual(r['absolute_integral'], 0)

    def test_full_independent_fixture(self):
        a, b = rows([(0, 1), ('1/3', 2), (1, 1)]), rows([(0, 2), ('1/4', 1), ('3/4', 2), (1, 1)])
        self.assertEqual(model.compare({'rows': a}, {'rows': b}, 'fixture'), audit.compare(a, b, 'fixture'))

    def test_boole_degree_five(self):
        for k in range(6): self.assertEqual(audit.boole(lambda x: x**k, Q(0), Q(1)), Q(1, k+1))

    def test_overlap_only(self):
        r = model.compare(geometry([(0, 1), (1, 1)]), geometry([('1/4', 2), ('3/4', 2)]), 'fixture')
        self.assertEqual(r['common_domain'], [Q(1, 4), Q(3, 4)]); self.assertEqual(r['signed_integral'], Q(1, 2))

    def test_no_overlap(self):
        with self.assertRaises(ValueError): model.compare(geometry([(0, 1), ('1/4', 1)]), geometry([('1/2', 1), (1, 1)]), 'fixture')

    def test_no_extrapolation(self):
        with self.assertRaises(ValueError): model.interpolate(rows([(0, 1), (1, 1)]), Q(2))

    def test_uiuc_parse_and_source_lines(self):
        raw = b'r/R c/R beta\n0.1 0.2 30\n0.5 0.3 20\n1 0.1 10\n'; spec = {'id': 'u', 'kind': 'uiuc', 'pair': 'fixture'}
        a, b = model.parse(raw, spec), audit.parse(raw, spec)
        self.assertEqual(a, b); self.assertEqual(a['rows'][1]['record_id'], 'u:line:3')

    def test_duplicate_stations(self):
        raw = b'r/R c/R beta\n0.1 0.2 30\n0.1 0.3 20\n1 0.1 10\n'
        for parse in [model.parse, audit.parse]:
            with self.assertRaises(ValueError): parse(raw, {'id': 'u', 'kind': 'uiuc', 'pair': 'fixture'})

    def test_bad_header(self):
        for parse in [model.parse, audit.parse]:
            with self.assertRaises(ValueError): parse(b'x y beta\n0 1 0\n0.5 1 0\n1 1 0', {'id': 'u', 'kind': 'uiuc', 'pair': 'fixture'})

    def test_nonfinite(self):
        for parse in [model.parse, audit.parse]:
            with self.assertRaises(ValueError): parse(b'r/R c/R beta\n0.1 NaN 0\n0.5 1 0\n1 1 0', {'id': 'u', 'kind': 'uiuc', 'pair': 'fixture'})

    def test_negative_chord(self):
        for parse in [model.parse, audit.parse]:
            with self.assertRaises(ValueError): parse(b'r/R c/R beta\n0.1 -1 0\n0.5 1 0\n1 1 0', {'id': 'u', 'kind': 'uiuc', 'pair': 'fixture'})

    def test_apc_normalization(self):
        raw = ('FIXTURE (fixture.dat)\nv1\nSimulation Date: fixture\n STATION CHORD TWIST\n (IN) (IN) (DEG) (IN**2)\n'
               '0 1 0 0 0 0 0 0 0 0 0 0 0 0\n1 2 0 0 0 0 0 0 0 0 0 0 0 0\n2 1 0 0 0 0 0 0 0 0 0 0 0 0\n\n'
               ' RADIUS: 2 PROPELLER RADIUS (IN)\n BLADES: 2 NUMBER OF BLADES\n').encode()
        spec = {'id': 'a', 'kind': 'apc', 'pair': 'fixture', 'label': 'FIXTURE'}
        a = model.parse(raw, spec); self.assertEqual(a, audit.parse(raw, spec)); self.assertEqual(a['rows'][1]['y'], 1)
        self.assertEqual(len(a['rows'][1]['source_values']), 14)

    def test_signed_decimal_exponent(self):
        self.assertEqual(model.numbers(['-0.125', '+2.5E-1']), [Q(-1, 8), Q(1, 4)])

    def test_angle_not_identified(self):
        r = model.compare(geometry([(0, 1), (1, 1)]), geometry([(0, 1), (1, 1)]), 'fixture')
        self.assertEqual(r['physical_angle_comparison'], 'NOT_ADMITTED_datum_unverified')
        self.assertEqual(r['physical_specimen_correspondence'], 'UNVERIFIED')

    def test_affine_antiderivative(self):
        self.assertEqual(model.integral([Q(1), Q(2)], Q(0), Q(1), 3), Q(13, 20))

    def test_endpoint_zero(self):
        r = model.compare(geometry([(0, 1), (1, 1)]), geometry([(0, 1), (1, 2)]), 'fixture')
        self.assertIsNone(r['cells'][0]['interior_zero']); self.assertEqual(r['absolute_integral'], Q(1, 2))

    def test_exact_serialization(self):
        import json
        d = {'x': Q(19, 23)}; self.assertEqual(record.unpack(json.loads(record.encoded(d))), d)


if __name__ == '__main__': unittest.main()
