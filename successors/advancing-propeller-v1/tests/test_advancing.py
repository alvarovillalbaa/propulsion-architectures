"""Exposed algebra/domain controls, separate from the published source analysis."""
from fractions import Fraction as Q
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model
import audit


def raw(lines): return ('J CT CP eta\n'+lines+'\n').encode()


class Controls(unittest.TestCase):
    def test_signed_rows_retained(self):
        r = model.parse(raw('0.1 0.2 0.3 0.1\n0.2 -0.1 0.2 -0.1'))
        self.assertEqual(r[1]['values'][1], Q(-1, 10)); self.assertEqual(r[1]['line'], 3)

    def test_header_refused(self):
        with self.assertRaises(ValueError): model.parse(b'J CT CP efficiency\n0.1 0.1 0.1 0.1\n')

    def test_duplicate_coordinate_refused(self):
        with self.assertRaises(ValueError): model.parse(raw('0.1 0.2 0.3 0.1\n0.1 0.2 0.3 0.1'))

    def test_internal_blank_refused(self):
        with self.assertRaises(ValueError): model.parse(raw('0.1 0.2 0.3 0.1\n\n0.2 0.2 0.3 0.1'))

    def test_exponent_refused(self):
        with self.assertRaises(ValueError): model.parse(raw('1e-1 0.2 0.3 0.1\n0.2 0.2 0.3 0.1'))

    def test_negative_J_refused(self):
        with self.assertRaises(ValueError): model.parse(raw('-0.1 0.2 0.3 0.1\n0.2 0.2 0.3 0.1'))

    def test_rounding_box_signed_precision(self):
        self.assertEqual(model.rounding('-0.010'), [Q(-21, 2000), Q(-19, 2000)])

    def test_square_root_certificate(self):
        for q in [Q(0), Q(4), Q(2), Q(1, 100000)]:
            l, h = model.root(q); self.assertLessEqual(l*l, q); self.assertGreaterEqual(h*h, q)

    def test_pi_other_construction(self):
        from decimal import localcontext
        with localcontext() as c:
            c.prec = 160; l, h = model.pi_box(); p = audit.gauss_pi()
            self.assertLess(audit.dec(l), p); self.assertGreater(audit.dec(h), p)

    def test_static_propulsive_efficiency_zero(self):
        r = model.parse(raw('0.0 0.1 0.1 0.0\n0.1 0.1 0.1 0.1'))
        p = model.point(r[0], model.pi_box()); self.assertEqual(p['eta_from_printed_coefficients'], 0)
        self.assertGreater(p['ideal_CP'][0], 0)

    def test_interior_peak(self):
        r = model.parse(raw('0.2 1.8 1.0 0.36\n1.8 0.2 1.0 0.36'))
        c = model.curve(r, model.pi_box()); p = c['interpolant_peak']
        self.assertEqual(p['eta'], [1, 1]); self.assertEqual(p['candidates'][0]['J'], [1, 1])
        audit.verify_curve(raw('0.2 1.8 1.0 0.36\n1.8 0.2 1.0 0.36'), model.pack(c), audit.gauss_pi())

    def test_boundary_peak(self):
        r = model.parse(raw('0.1 0.5 1.0 0.05\n0.3 0.5 1.0 0.15'))
        c = model.curve(r, model.pi_box()); self.assertTrue(c['interpolant_peak']['at_observed_support_boundary'])
        self.assertEqual(len(c['cells'][0]['candidates']), 2)

    def test_thrust_zero_clipping(self):
        r = model.parse(raw('0.1 0.2 0.3 0.1\n0.3 -0.2 0.3 -0.2'))
        c = model.segment(*r); self.assertEqual(c['domain'], [Q(1, 10), Q(1, 5)])
        self.assertEqual(c['candidates'][1]['eta'], [0, 0])

    def test_negative_thrust_cell_retained(self):
        r = model.parse(raw('0.1 -0.2 0.3 -0.1\n0.3 -0.3 0.3 -0.2'))
        self.assertEqual(model.segment(*r)['status'], 'EXCLUDED_NEGATIVE_THRUST')

    def test_power_zero_cell_retained(self):
        r = model.parse(raw('0.1 0.2 0.3 0.1\n0.3 0.2 0.0 0.0'))
        self.assertEqual(model.segment(*r)['status'], 'EXCLUDED_NONPOSITIVE_POWER')

    def test_flat_efficiency_keeps_ties(self):
        r = model.parse(raw('0.1 0.2 0.1 0.2\n0.3 0.2 0.3 0.2'))
        c = model.curve(r, model.pi_box()); self.assertEqual(c['interpolant_peak']['eta'], [Q(1, 5)]*2)
        self.assertEqual(len(c['interpolant_peak']['candidates']), 2)

    def test_independent_audit_rejects_wrong_peak(self):
        data = raw('0.2 1.8 1.0 0.36\n1.8 0.2 1.0 0.36')
        c = model.pack(model.curve(model.parse(data), model.pi_box())); changed = copy.deepcopy(c)
        changed['interpolant_peak']['eta'] = ['2', '2']
        with self.assertRaises(AssertionError): audit.verify_curve(data, changed, audit.gauss_pi())


if __name__ == '__main__': unittest.main()
