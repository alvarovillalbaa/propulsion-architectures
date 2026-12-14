"""T1 analytic exact identities and T2 authored in-memory beam fixtures."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import model


def beam():
    return [{'a': Q(0), 'b': Q(1), 'EI': Q(1)}]


class AnalyticT1(unittest.TestCase):
    data_tier = 'T1'

    def test_unit_tip_influence(self):
        k = model.kernels(beam())
        for x in [Q(0), Q(1, 7), Q(1, 2), Q(1)]:
            self.assertEqual(model.value(k, x), x*x*(3-x)/6)

    def test_uniform_force_and_moment(self):
        load = model.bands([(Q(0), Q(1))], Q(1))
        self.assertEqual(model.moments(load), (Q(1), Q(1, 2)))
        self.assertEqual(model.functional(model.kernels(beam()), load), Q(1, 8))

    def test_triangular_force_moment_deflection(self):
        load = [{'a': Q(0), 'b': Q(1), 'q0': Q(0), 'q1': Q(2)}]
        self.assertEqual(model.moments(load), (Q(1), Q(2, 3)))
        self.assertEqual(model.functional(model.kernels(beam()), load), Q(11, 60))

    def test_fixed_moment_uncapped_factor(self):
        r = model.bounds(beam(), Q(1), Q(1, 2), None)
        self.assertEqual(r['lower_m'], Q(5, 48))
        self.assertEqual(r['upper_m'], Q(1, 6))
        self.assertEqual(r['upper_m']/r['lower_m'], Q(8, 5))
        self.assertEqual(r['status'], 'SHARP_UNATTAINED_DENSITY_LIMITS')

    def test_equal_cap_uniform_unique(self):
        r = model.bounds(beam(), Q(1), Q(1, 2), Q(1))
        self.assertEqual(r['status'], 'ATTAINED_UNIQUE_LOAD')
        self.assertEqual(r['lower_m'], Q(1, 8))

    def test_cap_centroid_lower_boundary_unique(self):
        r = model.bounds(beam(), Q(1), Q(1, 4), Q(2))
        self.assertEqual(r['lower_load'], r['upper_load'])
        self.assertEqual(r['status'], 'ATTAINED_UNIQUE_LOAD')

    def test_cap_centroid_upper_boundary_unique(self):
        r = model.bounds(beam(), Q(1), Q(3, 4), Q(2))
        self.assertEqual(r['lower_load'], r['upper_load'])

    def test_infeasible_centroid_and_total_force(self):
        for mu, cap in [(Q(1, 3), Q(1)), (Q(1, 2), Q(1, 2)), (Q(1, 10), Q(2))]:
            self.assertEqual(model.bounds(beam(), Q(1), mu, cap)['status'], 'INFEASIBLE_CAP_MOMENTS')

    def test_ordinary_density_endpoints_refused(self):
        for mu in [Q(0), Q(1), Q(2)]:
            self.assertEqual(model.bounds(beam(), Q(1), mu, None)['status'], 'INFEASIBLE_ORDINARY_DENSITY_CENTROID')

    def test_zero_force_unique_or_impossible(self):
        self.assertEqual(model.bounds(beam(), Q(0), Q(0), Q(1))['status'], 'UNIQUE_ZERO_LOAD')
        self.assertEqual(model.bounds(beam(), Q(0), Q(1), Q(1))['status'], 'INFEASIBLE_ZERO_FORCE_NONZERO_MOMENT')

    def test_invalid_inputs_refuse(self):
        for force, moment, cap in [(Q(-1), Q(0), Q(1)), (Q(1), Q(-1), Q(1)), (Q(1), Q(1, 2), Q(0))]:
            with self.assertRaises(ValueError):
                model.bounds(beam(), force, moment, cap)

    def test_length_force_stiffness_scaling(self):
        base = model.bounds(beam(), Q(1), Q(1, 2), Q(2))
        changed = model.bounds([{'a': Q(0), 'b': Q(3), 'EI': Q(5)}], Q(7), Q(21, 2), Q(2))
        self.assertEqual(changed['lower_m']/base['lower_m'], Q(7*27, 5))
        self.assertEqual(changed['upper_m']/base['upper_m'], Q(7*27, 5))


class FixtureT2(unittest.TestCase):
    data_tier = 'T2'

    def setUp(self):
        self.sections = [{'a': Q(0), 'b': Q(1, 2), 'EI': Q(1)}, {'a': Q(1, 2), 'b': Q(1), 'EI': Q(1, 64)}]

    def test_stepped_kernel_continuity_and_global_primitive(self):
        kernel = model.kernels(self.sections)
        for cell in kernel:
            for j in range(5):
                x = cell['a']+(cell['b']-cell['a'])*Q(j, 4)
                self.assertEqual(model.value(kernel, x), audit.point_value(self.sections, x))

    def test_forward_backward_recurrence_matches_influence(self):
        loads = [{'a': Q(0), 'b': Q(1), 'q0': Q(1, 3), 'q1': Q(2)}]
        y, f, m, _ = audit.displacement(self.sections, loads)
        self.assertEqual(y, model.functional(model.kernels(self.sections), loads))
        self.assertEqual((f, m), model.moments(loads))

    def test_extrema_match_independent_interval_construction(self):
        r = model.bounds(self.sections, Q(3), Q(5, 3), Q(4))
        for upper, key in [(False, 'lower_load'), (True, 'upper_load')]:
            self.assertEqual(r[key], audit.density(self.sections, Q(3), Q(5, 3), Q(4), upper))

    def test_convex_secant_sign_certificate(self):
        k = model.kernels(self.sections)
        for a, b in [(Q(1, 4), Q(3, 4)), (Q(1, 8), Q(7, 8))]:
            va, vb = model.value(k, a), model.value(k, b)
            for j in range(65):
                x = Q(j, 64)
                residual = model.value(k, x)-(va+(vb-va)*(x-a)/(b-a))
                self.assertTrue(residual <= 0 if a <= x <= b else residual >= 0)

    def test_arbitrary_convex_load_mixtures_stay_in_extrema(self):
        # Three quite different shapes at the same force and centroid.
        shapes = [model.bands([(Q(0), Q(1))], Q(1)),
            model.bands([(Q(1, 4), Q(3, 4))], Q(2)),
            model.bands([(Q(0), Q(1, 4)), (Q(3, 4), Q(1))], Q(2))]
        r = model.bounds(self.sections, Q(1), Q(1, 2), Q(2))
        k = model.kernels(self.sections)
        for numerator in range(11):
            weight = Q(numerator, 10)
            # Nonnegative convex mixtures preserve both moments and density cap.
            y = weight*model.functional(k, shapes[0])+(1-weight)*model.functional(k, shapes[2])
            self.assertTrue(r['lower_m'] <= y <= r['upper_m'])

    def test_no_cap_tightens_with_increasing_concentration(self):
        limit = model.bounds(self.sections, Q(1), Q(1, 2), None)
        previous = None
        for cap in [Q(2), Q(4), Q(16), Q(256)]:
            r = model.bounds(self.sections, Q(1), Q(1, 2), cap)
            self.assertTrue(limit['lower_m'] < r['lower_m'] < r['upper_m'] < limit['upper_m'])
            if previous:
                self.assertTrue(r['lower_m'] < previous['lower_m'] and r['upper_m'] > previous['upper_m'])
            previous = r

    def test_known_body_load_is_an_additive_constant(self):
        body = model.bands([(Q(0), Q(1))], Q(3))
        body_y = model.functional(model.kernels(self.sections), body)
        r = model.bounds(self.sections, Q(1), Q(1, 2), Q(2))
        for key, bound in [('lower_load', 'lower_m'), ('upper_load', 'upper_m')]:
            y, _, _, _ = audit.displacement(self.sections, r[key]+body)
            self.assertEqual(y, r[bound]+body_y)

    def test_bad_section_topology_refuses(self):
        for sections in [[{'a': Q(1), 'b': Q(2), 'EI': Q(1)}], [{'a': Q(0), 'b': Q(1), 'EI': Q(0)}]]:
            with self.assertRaises(ValueError):
                model.kernels(sections)


if __name__ == '__main__':
    unittest.main()
