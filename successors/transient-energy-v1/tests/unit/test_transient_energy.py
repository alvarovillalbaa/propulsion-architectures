"""T1 exact arithmetic/records; T2 authored noncommuting finite-form controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import independent as secondary
import kernel
import record

MIXES = ['1/8', '1/4', '1/2']
TARGETS = [1, 10, 20]


def toy(**kw):
    args = dict(L=16, L0=4, eta=Q(1, 4), alpha=['1', '2'], tau=['1/10', '1/5'], mixes=MIXES, targets=TARGETS)
    args.update(kw)
    return kernel.family(**args)


class Arithmetic(unittest.TestCase):
    def test_exact_root(self):
        self.assertEqual(kernel.root(16), [4, 4])

    def test_irrational_root(self):
        a, b = kernel.root(2)
        self.assertLess(a*a, 2)
        self.assertGreater(b*b, 2)
        self.assertEqual(b-a, Q(1, 2**80))

    def test_small_root(self):
        a, b = kernel.root(Q(1, 3**30))
        self.assertTrue(0 < a*a <= Q(1, 3**30) <= b*b)

    def test_unresolved_small_family_root(self):
        with self.assertRaises(ValueError):
            toy(L=Q(1, 2**200), L0=Q(1, 2**200))

    def test_invalid_root(self):
        for x, bits in [(0, 80), (-1, 80), (1, True), (1, 0), (1, 257)]:
            with self.subTest(x=x, bits=bits), self.assertRaises(ValueError):
                kernel.root(x, bits)

    def test_secondary_root_containment(self):
        for x in [Q(1, 3), Q(77, 2), Q(1, 4), Q(1000000)]:
            a, b = kernel.root(x)
            c, d = secondary.root112(x)
            self.assertTrue(a <= c <= d <= b)

    def test_binary_ceiling_exact(self):
        for k in range(20):
            self.assertEqual(kernel.ceil_log2(2**k), k)

    def test_binary_ceiling_between(self):
        for k in range(1, 20):
            self.assertEqual(kernel.ceil_log2(Q(2**k+1, 2)), k)

    def test_bad_prefactor(self):
        with self.assertRaises(ValueError):
            kernel.ceil_log2(Q(1, 2))

    def test_bad_interval(self):
        for v in [[-1, 0], [2, 1]]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                kernel.interval(v)

    def test_form_domain(self):
        for kw in [dict(L=0), dict(L0=0), dict(L0=17), dict(eta=-1), dict(eta=1)]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                toy(**kw)

    def test_mixing_domain(self):
        for m in [[], ['0'], ['-1'], ['3/4'], ['1/4', '1/4']]:
            with self.subTest(m=m), self.assertRaises(ValueError):
                toy(mixes=m)

    def test_target_domain(self):
        for t in [[], [0], [-1], [True], [65]]:
            with self.subTest(t=t), self.assertRaises(ValueError):
                toy(targets=t)

    def test_exact_undamped(self):
        r = toy(alpha=[0, 0], tau=[0, 0])
        self.assertEqual(r['status'], 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION')
        self.assertEqual(r['candidates'], [])
        self.assertTrue(all(t['horizon_s'] is None for t in r['targets']))

    def test_undamped_member_in_broad_rectangle(self):
        r = toy(alpha=[0, 2], tau=[0, 1])
        self.assertEqual(r['status'], 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION')

    def test_mass_only_decay(self):
        r = toy(tau=[0, 0])
        self.assertEqual(r['velocity_damping_lower_s_minus1'], 1)
        self.assertEqual(r['damping_to_stiffness_upper_s'], Q(1, 8))
        self.assertEqual(len(r['candidates']), 3)

    def test_viscosity_only_decay(self):
        r = toy(alpha=[0, 0])
        self.assertEqual(r['velocity_damping_lower_s_minus1'], Q(6, 5))
        self.assertEqual(r['status'], 'UNIFORM_EXPONENTIAL_ENERGY_DECAY')

    def test_pure_bending_lower_bound_improves_relative_bound(self):
        self.assertEqual(toy(eta=Q(9, 10))['pure_bending_mass_lower_s_minus2'], 4)

    def test_lyapunov_positivity(self):
        for c in toy()['candidates']:
            self.assertGreaterEqual(c['lyapunov_lower'], Q(1, 2))
            self.assertLess(c['lyapunov_lower'], 1)
            self.assertGreater(c['lyapunov_upper'], 1)
            self.assertGreaterEqual(c['dissipation_margin_s_minus1'], 0)

    def test_horizon_integer_certificate(self):
        for c in toy()['candidates']:
            for t in c['targets']:
                self.assertEqual(c['energy_rate_s_minus1']*t['horizon_s'], t['integer_exponent'])
                self.assertLessEqual(c['energy_prefactor']/2**t['integer_exponent'], Q(1, 2**t['target_power']))

    def test_selected_horizon_is_least_declared(self):
        r = toy()
        for i, t in enumerate(r['targets']):
            self.assertEqual(t['horizon_s'], min(c['targets'][i]['horizon_s'] for c in r['candidates']))

    def test_tighter_targets_take_longer(self):
        r = toy()
        self.assertTrue(all(a['horizon_s'] < b['horizon_s'] for a, b in zip(r['targets'], r['targets'][1:])))

    def test_secondary_numerical_agreement(self):
        for L, L0, eta, alpha, tau in [(16, 4, Q(1, 4), [1, 2], [Q(1, 10), Q(1, 5)]),
            (Q(7, 3), 1, Q(3, 4), [0, 0], [1, 2]), (2, 2, 0, [0, 2], [0, 1]), (3, 1, 0, [10, 100], [100, 1000])]:
            self.assertEqual(kernel.family(L, L0, eta, alpha, tau, MIXES, TARGETS), secondary.rebuild(L, L0, eta, alpha, tau, MIXES, TARGETS))

    def test_uniform_simpson_geometry(self):
        card = {'root_radius_m': '2', 'sections': [{'a': '0', 'b': '3', 'B': '5', 'mu': '7'}]}
        self.assertEqual(secondary.centrifugal_fubini(card), Q(7, 5)*(Q(2*3**3, 6)+Q(3**4, 8)))

    def test_split_geometry_invariance(self):
        def section(a, b):
            return {'a': str(a), 'b': str(b), 'B': '5', 'mu': '7'}
        a = {'root_radius_m': '2', 'sections': [section(0, 3)]}
        b = {'root_radius_m': '2', 'sections': [section(0, 1), section(1, 3)]}
        self.assertEqual(secondary.centrifugal_fubini(a), secondary.centrifugal_fubini(b))

    def test_bad_geometry(self):
        for card in [{'root_radius_m': '0', 'sections': []}, {'root_radius_m': '-1', 'sections': []},
            {'root_radius_m': '0', 'sections': [{'a': '1', 'b': '2', 'B': '1', 'mu': '1'}]}]:
            with self.subTest(card=card), self.assertRaises(ValueError):
                secondary.centrifugal_fubini(card)


class Records(unittest.TestCase):
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):
            record.decode(b'{"a":1,"a":2}')

    def test_nonfinite_json(self):
        for name in ['NaN', 'Infinity', '-Infinity']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                record.decode('{"a":'+name+'}')

    def test_exact_roundtrip(self):
        self.assertEqual(record.decode(record.encoded({'q': Q(2, 3)})), {'q': '2/3'})

    def test_exclusive_outcome(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'out.json'
            record.write(p, {'first': True})
            with self.assertRaises(FileExistsError):
                record.write(p, {'first': False})
            self.assertEqual(record.load(p), {'first': True})

    def test_confined_path(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ['../x', '/tmp/x']:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    record.child(Path(d), name)


class NoncommutingForms(unittest.TestCase):
    def test_energy_and_virial_cancellation(self):
        # T2: K0 and G do not commute; this verifies the identity, not the PDE.
        K, C = [[8, 2], [2, 6]], [[14, 0], [0, 8]]
        def dot(x, y):
            return sum(a*b for a, b in zip(x, y))
        def mat(A, x):
            return [dot(row, x) for row in A]
        self.assertNotEqual(4*2, 2*2)
        for n in range(-8, 9):
            u, v = [Q(n, 3), Q(2-n, 5)], [Q(n+1, 4), Q(n-1, 7)]
            acc = [-a-b for a, b in zip(mat(K, u), mat(C, v))]
            self.assertEqual(dot(v, acc)+dot(u, mat(K, v)), -dot(v, mat(C, v)))
            self.assertEqual(dot(v, v)+dot(u, acc)+dot(u, mat(C, v)), dot(v, v)-dot(u, mat(K, u)))
            E = (dot(v, v)+dot(u, mat(K, u)))/2
            F = E+dot(u, v)+dot(u, mat(C, u))/2
            dF = -dot(v, mat(C, v))+dot(v, v)-dot(u, mat(K, u))
            self.assertTrue(E/2 <= F <= 5*E)
            self.assertLessEqual(dF, -2*E)


if __name__ == '__main__':
    unittest.main()
