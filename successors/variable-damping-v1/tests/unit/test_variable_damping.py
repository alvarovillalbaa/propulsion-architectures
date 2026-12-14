"""T1 exact scalar/record checks; T2 authored noncommuting matrix form controls."""
from fractions import Fraction as Q
import importlib.util
from itertools import combinations, permutations, product
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import independent
import kernel
import record

MIXES, TARGETS = ['1/8', '1/4', '1/2'], [1, 10, 20]


def family(alpha=('1/10', '1'), tau=('1/100', '1/10')):
    return kernel.family(2, 2, Q(7, 17), alpha, tau, MIXES, TARGETS)


def determinant(matrix):
    n = len(matrix)
    total = Q(0)
    for p in permutations(range(n)):
        sign = (-1)**sum(p[i] > p[j] for i in range(n) for j in range(i+1, n))
        term = Q(sign)
        for i in range(n):
            term *= matrix[i][p[i]]
        total += term
    return total


def positive_semidefinite(matrix):
    n = len(matrix)
    return all(determinant([[matrix[i][j] for j in ix] for i in ix]) >= 0
        for size in range(1, n+1) for ix in combinations(range(n), size))


class ScalarBounds(unittest.TestCase):
    def test_zero_root(self):
        self.assertEqual(kernel.root(0), [0, 0])

    def test_exact_root(self):
        self.assertEqual(kernel.root(4), [2, 2])

    def test_irrational_outward_root(self):
        a, b = kernel.root(2)
        self.assertTrue(a*a < 2 < b*b)
        self.assertEqual(b-a, Q(1, 2**80))

    def test_separate_roots(self):
        for x in [Q(1, 2**400), Q(31, 7), Q(10**30), Q(0)]:
            self.assertEqual(kernel.root(x), independent.root(x))

    def test_negative_root(self):
        with self.assertRaises(ValueError):
            kernel.root(-1)

    def test_binary_ceiling_boundary(self):
        self.assertEqual([kernel.ceil_log2(Q(x)) for x in [1, 2, 3, 4]], [0, 1, 2, 2])

    def test_spread_constants(self):
        f = family()
        self.assertEqual(f['relative_spread_to_actual_damping_upper'], Q(9, 10))
        self.assertEqual(f['damping_spread_to_stiffness_upper_s'], Q(27, 50))
        self.assertEqual(f['cross_form_product_upper_s'], Q(243, 500))

    def test_all_candidates_positive(self):
        for c in family()['candidates']:
            self.assertGreater(c['energy_rate_s_minus1'], 0)
            self.assertGreaterEqual(c['lyapunov_lower'], Q(1, 2))
            self.assertGreaterEqual(c['dissipation_matrix_determinant_lower_s_minus2'], 0)

    def test_rationalization_small_rate(self):
        f = family((str(Q(1, 10**40)), str(Q(1, 10**30))), ('0', '0'))
        self.assertTrue(all(c['energy_rate_s_minus1'] > 0 for c in f['candidates']))

    def test_large_spread_positive(self):
        f = family(('1/1000', '100000'), ('1/100000', '1000'))
        self.assertTrue(all(c['dissipation_numerator_s_minus2'] > 0 for c in f['candidates']))

    def test_separate_complete_family(self):
        self.assertEqual(family(), independent.family(2, 2, Q(7, 17), ['1/10', '1'], ['1/100', '1/10'], MIXES, TARGETS))

    def test_undamped_history_obstruction(self):
        f = family(('0', '1'), ('0', '1'))
        self.assertEqual(f['status'], 'UNDAMPED_HISTORY_NO_UNIFORM_CONTRACTION')
        self.assertEqual(f['candidates'], [])
        self.assertTrue(all(t['horizon_s'] is None for t in f['targets']))

    def test_zero_component_relative_spread(self):
        self.assertEqual(family(('0', '0'))['relative_spread_to_actual_damping_upper'], Q(9, 10))

    def test_zero_width_constant_parity(self):
        path = record.OWNER/'successors/transient-energy-v1/kernel.py'
        spec = importlib.util.spec_from_file_location('_variable_damping_test_old_kernel', path)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        args = 2, 2, Q(7, 17), ['1/10', '1/10'], ['1/100', '1/100'], MIXES, TARGETS
        before, after = old.family(*args), kernel.family(*args)
        self.assertEqual(after['cross_form_product_upper_s'], 0)
        for a, b in zip(before['candidates'], after['candidates'], strict=True):
            for k in ['epsilon_s_minus1', 'lyapunov_lower', 'lyapunov_upper', 'energy_prefactor', 'energy_rate_s_minus1', 'targets']:
                self.assertEqual(a[k], b[k])

    def test_zero_width_separate_parity(self):
        args = 2, 2, Q(7, 17), ['1/10', '1/10'], ['0', '0'], MIXES, TARGETS
        self.assertEqual(kernel.family(*args), independent.family(*args))

    def test_selected_horizon_minimum(self):
        f = family()
        for i, t in enumerate(f['targets']):
            candidates = [c['targets'][i]['horizon_s'] for c in f['candidates']]
            self.assertEqual(t['horizon_s'], min(candidates))
            self.assertEqual(t['candidate_index'], candidates.index(min(candidates)))

    def test_horizon_binary_inequality(self):
        for c in family()['candidates']:
            k, P = c['prefactor_binary_ceiling_power'], c['energy_prefactor']
            self.assertTrue(P <= 2**k and (k == 0 or P > 2**(k-1)))
            for t in c['targets']:
                self.assertEqual(t['horizon_s'], (k+t['target_power'])/c['energy_rate_s_minus1'])

    def test_bad_coercivity(self):
        with self.assertRaises(ValueError):
            kernel.family(1, 2, 0, [1, 2], [0, 1], MIXES, TARGETS)

    def test_bad_parameter_interval(self):
        with self.assertRaises(ValueError):
            family(('2', '1'))

    def test_bad_mix(self):
        with self.assertRaises(ValueError):
            kernel.family(2, 2, 0, [1, 2], [0, 1], ['3/4'], TARGETS)

    def test_boolean_target(self):
        with self.assertRaises(ValueError):
            kernel.family(2, 2, 0, [1, 2], [0, 1], MIXES, [True])


class NoncommutingControls(unittest.TestCase):
    def test_source_form_lower(self):
        self.assertTrue(positive_semidefinite([[Q(4, 17), Q(-10, 17)], [Q(-10, 17), Q(25, 17)]]))

    def test_whole_state_Lyapunov_matrix_at_corners(self):
        K = [[Q(3), Q(1)], [Q(1), Q(6)]]
        Cmin = [Q(3, 25), Q(3, 20)]
        for c in family()['candidates']:
            e, mu = c['epsilon_s_minus1'], c['dissipation_coefficient_interval_s_minus1'][0]
            H = [[K[i][j] if i < 2 and j < 2 else Q(i == j) if i >= 2 and j >= 2 else Q(0) for j in range(4)] for i in range(4)]
            P = [row[:] for row in H]
            for i in range(2):
                P[i][i] += e*Cmin[i]
                P[i][i+2] = P[i+2][i] = e
            self.assertTrue(positive_semidefinite([[P[i][j]-c['lyapunov_lower']*H[i][j] for j in range(4)] for i in range(4)]))
            self.assertTrue(positive_semidefinite([[c['lyapunov_upper']*H[i][j]-P[i][j] for j in range(4)] for i in range(4)]))
            for alpha, tau in product([Q(1, 10), Q(1)], [Q(1, 100), Q(1, 10)]):
                C = [alpha+2*tau, alpha+5*tau]
                matrix = [[Q(0) for _ in range(4)] for _ in range(4)]
                for i in range(2):
                    for j in range(2):
                        matrix[i][j] = (2*e-mu)*K[i][j]
                    matrix[i][i+2] = matrix[i+2][i] = e*(C[i]-Cmin[i])
                    matrix[i+2][i+2] = 2*C[i]-2*e-mu
                self.assertTrue(positive_semidefinite(matrix), (alpha, tau, c['mix']))

class Records(unittest.TestCase):
    def test_strict_json(self):
        for raw in ['{"x":1,"x":2}', '{"x":NaN}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                record.decode(raw)

    def test_exclusive_write(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'r.json'
            record.write(p, {'x': Q(1, 3)})
            with self.assertRaises(FileExistsError):
                record.write(p, {})

    def test_confined_source(self):
        with self.assertRaises(ValueError):
            record.child(record.HERE, '../outside')

    def test_boolean_identity(self):
        self.assertNotEqual(record.encoded({'id': 0}), record.encoded({'id': False}))


if __name__ == '__main__':
    unittest.main()
