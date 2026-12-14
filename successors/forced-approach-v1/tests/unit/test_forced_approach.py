"""T1 exact arithmetic; T2 authored noncommuting complex-form controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import independent as secondary
import kernel
import record

CANDIDATES = [{'energy_prefactor': '4', 'energy_rate_s_minus1': '1'},
    {'energy_prefactor': '8', 'energy_rate_s_minus1': '2'}, {'energy_prefactor': '16', 'energy_rate_s_minus1': '3'}]


class ExactBounds(unittest.TestCase):
    def test_zero_frequency(self):
        r = kernel.resolvent(4, 0, 0, 0, 1)
        self.assertEqual(r['form_modulus_squared_lower'], 1)
        self.assertEqual(r['twice_initial_energy_ratio_upper'], 1)

    def test_undamped_subcritical(self):
        r = kernel.resolvent(4, 1, 0, 0, 1)
        self.assertEqual(r['mass_stiffness_ratio_witness_s2'], Q(1, 4))
        self.assertEqual(r['phasor_gain_squared_upper'], Q(16, 9))

    def test_undamped_unresolved(self):
        self.assertIsNone(kernel.resolvent(4, 4, 0, 0, 1)['phasor_gain_squared_upper'])
        self.assertIsNone(kernel.resolvent(4, 100, 0, 0, 1)['phasor_gain_squared_upper'])

    def test_mass_only_global_gain(self):
        self.assertEqual(kernel.resolvent(1, 16, 2, 0, 1)['phasor_gain_squared_upper'], 5)

    def test_viscosity_only_gain(self):
        self.assertEqual(kernel.resolvent(1, 16, 0, Q(1, 2), Q(1, 2))['phasor_gain_squared_upper'], 1)

    def test_left_endpoint_minimum(self):
        self.assertEqual(kernel.resolvent(4, 2, 10, 10, 1)['mass_stiffness_ratio_witness_s2'], 0)

    def test_initial_energy_high_frequency_factor(self):
        r = kernel.resolvent(4, 16, 2, 0, 1)
        self.assertEqual(r['twice_initial_energy_ratio_upper'], 4*r['phasor_gain_squared_upper'])

    def test_whole_quadratic_lower(self):
        r = kernel.resolvent(4, 20, Q(1, 3), Q(1, 10), Q(1, 4))
        for i in range(101):
            a = Q(i, 400)
            self.assertGreaterEqual((1-20*a)**2+20*(a/3+Q(1, 40))**2, r['form_modulus_squared_lower'])

    def test_independent_quadratic_cases(self):
        for t in [0, Q(1, 2), 4, 100]:
            for a, tau in [(0, 0), (1, 0), (0, Q(1, 10)), (10, 10)]:
                self.assertEqual(kernel.resolvent(4, t, a, tau, Q(1, 3)), secondary.gain(4, t, a, tau, Q(1, 3)))

    def test_invalid_form_domain(self):
        for args in [(0, 1, 1, 1, 1), (1, -1, 1, 1, 1), (1, 1, -1, 1, 1), (1, 1, 1, -1, 1), (1, 1, 1, 1, 0), (1, 1, 1, 1, 2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                kernel.resolvent(*args)

    def test_exact_root(self):
        self.assertEqual(kernel.root_upper(0), 0)
        self.assertEqual(kernel.root_upper(Q(1, 4)), Q(1, 2))

    def test_root_outward(self):
        u = kernel.root_upper(2)
        self.assertTrue((u-Q(1, 2**80))**2 < 2 < u*u)

    def test_secondary_root_agrees(self):
        for x in [0, 2, Q(1, 4), Q(1, 2**200), Q(177, 37)]:
            self.assertEqual(kernel.root_upper(x), secondary.norm_upper(x))

    def test_negative_root(self):
        with self.assertRaises(ValueError):
            kernel.root_upper(-1)

    def test_integer_ceiling(self):
        self.assertEqual(kernel.ceil_log2(1), 0)
        for i in range(1, 32):
            self.assertEqual(kernel.ceil_log2(2**i), i)
            self.assertEqual(kernel.ceil_log2(Q(2**i+1, 2)), i)

    def test_no_margin(self):
        for x in [None, 0, -1]:
            self.assertEqual(kernel.horizon(1, x, CANDIDATES)['status'], 'NO_STRICT_ERROR_MARGIN')

    def test_missing_resolvent(self):
        self.assertEqual(kernel.horizon(None, 1, CANDIDATES)['status'], 'NO_UNIFORM_RESOLVENT_BOUND')

    def test_instant_nonincrease(self):
        self.assertEqual(kernel.horizon(Q(1, 100), Q(1, 10), [])['status'], 'INSTANT_ENERGY_NONINCREASE_BOUND')

    def test_missing_decay(self):
        self.assertEqual(kernel.horizon(1, Q(1, 10), [])['status'], 'NO_UNIFORM_ENERGY_DECAY_BOUND')

    def test_factored_time_minimum(self):
        r = kernel.horizon(1, Q(1, 10), CANDIDATES)
        self.assertEqual(r['integer_exponents'], [9, 10, 11])
        self.assertEqual(r['candidate_index'], 2)

    def test_independent_time_matches(self):
        for B in [None, Q(1, 1000), 1, Q(37, 2)]:
            for delta in [None, 0, Q(1, 10), 2]:
                self.assertEqual(kernel.horizon(B, delta, CANDIDATES), secondary.approach(B, delta, CANDIDATES))

    def test_margin_equality_is_unavailable(self):
        j = {'steady_norm_upper': '1/10', 'twice_initial_energy_ratio_upper': '1'}
        r = kernel.target(j, {'candidates': CANDIDATES}, '1/10')
        self.assertEqual(r['quasistatic_margin'], 0)
        self.assertEqual(r['quasistatic']['status'], 'NO_STRICT_ERROR_MARGIN')

    def test_strict_margin_uses_difference(self):
        j = {'steady_norm_upper': '1/100', 'twice_initial_energy_ratio_upper': '1'}
        r = kernel.target(j, {'candidates': CANDIDATES}, '1/10')
        self.assertEqual(r['quasistatic_margin'], Q(9, 100))
        self.assertEqual(r['quasistatic'], kernel.horizon(1, Q(9, 100), CANDIDATES))

    def test_invalid_energy_certificate(self):
        for c in [{'energy_prefactor': '0', 'energy_rate_s_minus1': '1'}, {'energy_prefactor': '2', 'energy_rate_s_minus1': '0'}]:
            with self.subTest(c=c), self.assertRaises(ValueError):
                kernel.horizon(1, Q(1, 10), [c])

    def test_record_duplicate_and_nonfinite(self):
        for raw in ['{"a":1,"a":2}', '{"a":NaN}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                record.decode(raw)

    def test_exclusive_outcome(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'out.json'
            record.write(p, {'a': Q(1, 3)})
            with self.assertRaises(FileExistsError):
                record.write(p, {})
            self.assertEqual(record.load(p), {'a': '1/3'})

    def test_path_confinement(self):
        with self.assertRaises(ValueError):
            record.child(record.HERE, '../x')

    def test_noncommuting_complex_form_control(self):
        # T2: exact K0/G noncommutation and complex form norm inequalities.
        def form(A, x, y):
            return sum(x[i]*A[i][j]*y[j] for i in range(2) for j in range(2))
        K, C = [[8, 2], [2, 6]], [[Q(7, 5), 0], [0, Q(6, 5)]]
        inv = [[Q(3, 22), Q(-1, 22)], [Q(-1, 22), Q(2, 11)]]
        def multiply(A, x):
            return [sum(a*b for a, b in zip(row, x)) for row in A]
        for nu in [1, 2, 10]:
            bound = kernel.resolvent(4, nu*nu, 1, Q(1, 10), Q(1, 4))['phasor_gain_squared_upper']
            for n in range(-4, 5):
                a, b = [Q(n, 3), Q(1, 5)], [Q(1-n, 7), Q(n+1, 4)]
                # u0=(I-nu^2 K^-1+i nu K^-1 C)h; h=a+i*b.
                real = [a[i]-nu*nu*multiply(inv, a)[i]-nu*multiply(inv, multiply(C, b))[i] for i in range(2)]
                imag = [b[i]-nu*nu*multiply(inv, b)[i]+nu*multiply(inv, multiply(C, a))[i] for i in range(2)]
                hnorm = form(K, a, a)+form(K, b, b)
                f_norm = form(K, real, real)+form(K, imag, imag)
                self.assertLessEqual(hnorm, bound*f_norm)
                for co, si in [(1, 0), (0, 1), (Q(3, 5), Q(4, 5))]:
                    up = [co*x-si*y for x, y in zip(a, b)]
                    vp = [nu*(si*x+co*y) for x, y in zip(a, b)]
                    self.assertLessEqual(form(K, up, up)+sum(x*x for x in vp), max(1, Q(nu*nu, 4))*hnorm)


if __name__ == '__main__':
    unittest.main()
