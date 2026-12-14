"""Authored modal and exact assembly controls; no complete source matrix."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import kernel
import record


def fixture():
    return [{'a': F(0), 'b': F(1), 'B': F(2), 'mu': F(3), 'radius': F(0), 'q': [F(1), F(2)]}]


def cards():
    return {'energy_norm_interval': ['1', '1'], 'residual_dual_bound_interval': ['0', '0']}, {'residual_dual_bound_interval': ['0', '0']}


class Controls(unittest.TestCase):
    def test_01_modal_RMS_identity(self):
        self.assertEqual(kernel.uniform_squared(F(1), F(4)), F(5, 9))

    def test_02_particular_is_smaller(self):
        self.assertGreater(kernel.uniform_squared(F(1), F(4)), F(1, 9))

    def test_03_monotone_frequency(self):
        vals = [kernel.uniform_squared(v, F(4)) for v in map(F, ['1/100', '1/10', '1'])]
        self.assertEqual(vals, sorted(vals))
        self.assertEqual(len(set(vals)), 3)

    def test_04_low_frequency_order(self):
        r = F(1, 1000000)
        value = kernel.uniform_squared(r, F(1))
        self.assertTrue(r < value < r*(1+4*r))

    def test_05_exact_square_roots(self):
        self.assertEqual(kernel.root(F(4)), [F(2), F(2)])
        self.assertEqual(audit.square_root(F(0)), [F(0), F(0)])

    def test_06_root_routes_and_squares(self):
        for q in map(F, ['1/3', '2', '9/4', '1/100000', '10000']):
            a, b = kernel.root(q)
            self.assertEqual([a, b], audit.square_root(q))
            self.assertLessEqual(a*a, q)
            self.assertGreaterEqual(b*b, q)

    def test_07_negative_root_refused(self):
        with self.assertRaises(AssertionError):
            kernel.root(F(-1))

    def test_08_zero_sine_frequency_not_uniform_metric(self):
        with self.assertRaises(AssertionError):
            kernel.uniform_squared(F(0), F(4))

    def test_09_pole_or_above_gate_refused(self):
        for nu2 in [F(4), F(5)]:
            with self.assertRaises(AssertionError):
                audit.uniform(nu2, F(4))

    def test_10_authored_forms_agree(self):
        a = record.engine('primary').forms(fixture(), 2)
        b = record.engine('audit').forms(fixture(), 2)
        self.assertEqual(record.form_digest(a), record.form_digest(b))

    def test_11_authored_state_and_mass_agree(self):
        mesh = fixture()
        a, b = record.engine('primary'), record.engine('audit')
        af, bf = a.forms(mesh, 2), b.forms(mesh, 2)
        x, y = a.state(mesh, af, F(1), F(1, 100)), b.state(mesh, bf, F(1), F(1, 100))
        self.assertEqual(x, y)
        mass = sum(x['x'][i]*af['M'][i][j]*x['x'][j] for i in range(2) for j in range(2))
        self.assertGreater(mass, 0)

    def test_12_clamp_basis_identity(self):
        e = record.engine('primary')
        bs = e.basis(fixture(), 2)
        self.assertTrue(all(b[0][0][0] == 0 and b[0][1][0] == 0 for b in bs))

    def test_13_component_bound_routes(self):
        st, dy = cards()
        a = kernel.mass_interval(F(4), st, dy, F(1), F(4))
        self.assertEqual(a, [F(2), F(2)])
        self.assertEqual(a, audit.onset_bounds(F(4), st, dy, F(1), F(4)))

    def test_14_zero_static_denominator_refused(self):
        st, dy = cards()
        st['energy_norm_interval'] = ['0', '0']
        with self.assertRaises(AssertionError):
            kernel.mass_interval(F(4), st, dy, F(1), F(4))

    def test_15_RMS_combination_routes(self):
        part, onset = [F(1, 3)]*2, [F(2, 3)]*2
        a = kernel.rms(part, onset, F(1), F(4))
        self.assertEqual(a, audit.rms_bounds(part, onset, F(1), F(4)))
        self.assertLessEqual(a[0]**2, F(5, 9))
        self.assertGreaterEqual(a[1]**2, F(5, 9))

    def test_16_worst_load_direction(self):
        self.assertLess(audit.uniform(F(1), F(5))[1], audit.uniform(F(1), F(4))[0])

    def test_17_initial_velocity_cancellation(self):
        nu, natural, g = F(1), F(2), F(4, 3)
        homogeneous_amplitude = -nu*g/natural
        self.assertEqual(nu*g+natural*homogeneous_amplitude, 0)

    def test_18_certified_budget(self):
        self.assertEqual(kernel.classify([F(0), F(1, 100)], F(1, 100)), 'SOURCE_SINE_RMS_BUDGET_CERTIFIED')

    def test_19_refuted_budget(self):
        self.assertEqual(kernel.classify([F(1, 10), F(1)], F(1, 100)), 'SOURCE_SINE_RMS_BUDGET_REFUTED')

    def test_20_unresolved_budget(self):
        self.assertEqual(kernel.classify([F(0), F(1)], F(1, 100)), 'SOURCE_SINE_RMS_BUDGET_UNRESOLVED')

    def test_21_force_scale_cancels(self):
        st, dy = cards()
        a = kernel.mass_interval(F(4), st, dy, F(1), F(4))
        st['energy_norm_interval'] = ['2', '2']
        self.assertEqual(a, kernel.mass_interval(F(16), st, dy, F(1), F(4)))

    def test_22_RMS_preserves_particular_lower(self):
        a = kernel.rms([F(1, 3)]*2, [F(2, 3)]*2, F(1), F(4))
        self.assertGreater(a[0], F(1, 3))

    def test_23_all_time_amplitude_upper(self):
        a = kernel.rms([F(1, 3)]*2, [F(2, 3)]*2, F(1), F(4))
        self.assertLess(a[1], F(1, 3)+F(2, 3))

    def test_24_two_mode_time_average(self):
        # Static modal amplitudes1,1;frequencies2,3 and drive1 share period2*pi.
        P2 = (4*F(1, 3)**2+9*F(1, 8)**2)/13
        S2 = (F(4, 3)**2+F(9, 8)**2)/13
        exact = (4*kernel.uniform_squared(F(1), F(4))+9*kernel.uniform_squared(F(1), F(9)))/13
        self.assertEqual(P2+S2, exact)


if __name__ == '__main__':
    unittest.main()
