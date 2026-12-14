"""Exposed separate T2fixtures for boundary mass,mode counts and readout algebra."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common
import numeric
import kernel
import finite_elements as fe
import audit


class RootInertiaControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = common.load(common.HERE/'protocol.json'); cls.inputs = common.load(common.HERE/'inputs.json')
        cls.k, cls.mu = Q(3, 2), Q(2, 3)
        cls.roots = [numeric.root(cls.k, cls.mu, n, cls.protocol) for n in range(3)]
        cls.massless = numeric.root(cls.k, Q(0), 0, cls.protocol)

    def test_pi_enclosure(self):
        self.assertTrue(Q('3.141592653589793238462643383279') < Q(numeric.PI.lo) <= Q(numeric.PI.hi) < Q('3.141592653589793238462643383280'))

    def test_reduced_trigonometry_at_high_angle(self):
        angle = 5*numeric.PI/2
        sine = numeric.trig(angle); cosine = numeric.trig(angle, True)
        self.assertLessEqual(sine.lo, 1); self.assertGreaterEqual(sine.hi, 1)
        self.assertLessEqual(cosine.lo, 0); self.assertGreaterEqual(cosine.hi, 0)

    def test_negative_angle_parity(self):
        positive = numeric.trig(Q(7)); negative = numeric.trig(Q(-7))
        self.assertLessEqual(positive.lo, negative.lo.copy_negate()); self.assertGreaterEqual(positive.hi, negative.hi.copy_negate())

    def test_all_three_continuum_branches(self):
        for n, r in enumerate(self.roots):
            lo, hi = map(Q, r['beta_exact'])
            left = 0 if n == 0 else (Q(n)-Q(1, 2))*Q(numeric.PI.hi)
            self.assertTrue(left < lo < hi < (Q(n)+Q(1, 2))*Q(numeric.PI.lo))
            self.assertLessEqual(hi-lo, Q(self.protocol['continuum_root_width_exact']))

    def test_higher_root_can_be_below_n_pi(self):
        root = numeric.root(Q(1, 2), Q(2), 1, self.protocol)
        self.assertLess(Q(root['beta_exact'][1]), Q(numeric.PI.lo))

    def test_added_inertia_lowers_first_root(self):
        self.assertLess(Q(self.roots[0]['beta_exact'][1]), Q(self.massless['beta_exact'][0]))

    def test_modal_mass_fraction(self):
        q = kernel.quantities(self.roots[0], self.mu)
        lo, hi = map(Q, q['root_modal_mass_fraction'])
        self.assertTrue(0 < lo <= hi < 1)

    def test_massless_root_participation_zero(self):
        self.assertEqual(kernel.quantities(self.massless, Q(0))['root_modal_mass_fraction'], ['0', '0'])

    def test_root_inertia_enters_only_mass(self):
        a = fe.matrices(self.k, Q(0), 4); b = fe.matrices(self.k, self.mu, 4)
        self.assertEqual(a[:2], b[:2]); self.assertEqual(a[2][1:], b[2][1:]); self.assertEqual(b[2][0]-a[2][0], self.mu)

    def test_exact_zero_pivot_count(self):
        self.assertEqual(fe.count(Q(1), Q(0), 1, Q(6)), 1)
        self.assertEqual(audit.ldl_count(Q(1), Q(0), 1, Q(6)), 1)

    def test_integer_and_block_ldl_counts(self):
        for lam, count in ((Q(0), 0), (Q(6), 1), (Q(20), 2)):
            self.assertEqual(fe.count(Q(1), Q(0), 1, lam), count)
            self.assertEqual(audit.ldl_count(Q(1), Q(0), 1, lam), count)

    def test_three_FE_mode_brackets(self):
        for n in range(3):
            r = fe.mode(self.k, self.mu, 8, n, Q('1e-9'))
            self.assertEqual(r['exact_inertia_counts'], [n, n+1])
            self.assertEqual([audit.ldl_count(self.k, self.mu, 8, Q(v)) for v in r['lambda_exact']], [n, n+1])

    def test_FE_mass_variation(self):
        a = fe.mode(self.k, Q(0), 8, 0, Q('1e-9')); b = fe.mode(self.k, self.mu, 8, 0, Q('1e-9'))
        self.assertLess(Q(b['lambda_exact'][1]), Q(a['lambda_exact'][0]))

    def test_static_series_compliance(self):
        for n in (1, 4, 16):
            self.assertEqual(fe.static(self.k, n), 1+1/self.k)

    def test_positive_discrete_energy(self):
        n = 2; kd, ko, md, mo = fe.matrices(self.k, self.mu, n); v = [Q(1), Q(-2), Q(1)]
        energy = sum(d*x*x for d, x in zip(kd, v))+2*ko*sum(a*b for a, b in zip(v, v[1:]))
        inertia = sum(d*x*x for d, x in zip(md, v))+2*mo*sum(a*b for a, b in zip(v, v[1:]))
        self.assertGreater(energy, 0); self.assertGreater(inertia, 0)

    def test_massless_pair_roundtrip(self):
        pair = kernel.inverse_pair(numeric.I(*self.massless['beta_exact']), self.k, self.protocol)
        self.assertEqual(pair['status'], 'ADMITTED')
        lo, hi = map(Q, pair['inferred_G_over_true']); self.assertTrue(lo <= 1 <= hi)

    def test_incompatible_signature_is_not_fitted(self):
        pair = kernel.inverse_pair(numeric.I(Q(1, 10)), self.k, self.protocol)
        self.assertEqual(pair['status'], 'INCOMPATIBLE'); self.assertIsNone(pair['inferred_G_over_true'])

    def test_equal_readout_alternative(self):
        alt = kernel.alternative(numeric.I(*self.roots[0]['beta_exact']), self.k, Q(101, 100), self.inputs)
        self.assertLess(Q(alt['rigidity_ratio_exact']), 1); self.assertGreater(Q(alt['physical_root_stiffness_ratio_exact']), 1)
        self.assertEqual(Q(alt['static_compliance_ratio_exact']), 1)
        self.assertGreater(Q(alt['mu_alternative'][0]), 0)
        lo, hi = map(Q, alt['frequency_squared_ratio']); self.assertTrue(lo <= 1 <= hi)

    def test_alternative_nu_and_correlated_semantics(self):
        alt = kernel.alternative(numeric.I(*self.roots[0]['beta_exact']), self.k, Q(51, 50), self.inputs)
        self.assertTrue(alt['coefficient_enclosures_are_correlated_definitions'])
        self.assertEqual(len(alt['isotropic_diagnostics']), 3)
        self.assertTrue(all(v['status'] == 'IN_DOMAIN' for v in alt['isotropic_diagnostics']))

    def test_no_unchanged_alternative(self):
        with self.assertRaises(ValueError):
            kernel.alternative(numeric.I(*self.roots[0]['beta_exact']), self.k, Q(1), self.inputs)

    def test_spectrum_domain(self):
        for k, mu, n in ((Q(0), Q(1), 0), (Q(1), Q(-1), 0), (Q(1), Q(1), 3)):
            with self.assertRaises(ValueError):
                numeric.root(k, mu, n, self.protocol)

    def test_FE_domain(self):
        for k, mu, n in ((Q(0), Q(1), 1), (Q(1), Q(-1), 1), (Q(1), Q(1), 0)):
            with self.assertRaises(ValueError):
                fe.matrices(k, mu, n)

    def test_strict_exact_records_and_exclusive_writes(self):
        with tempfile.TemporaryDirectory(prefix='ae03-root-inertia-') as temporary:
            p = Path(temporary)/'one.json'; common.write(p, {'q': Q(1, 3)})
            self.assertEqual(common.load(p), {'q': Q(1, 3)})
            with self.assertRaises(FileExistsError):
                common.write(p, {})
            p = Path(temporary)/'bad.json'
            for text in ('{"a":1,"a":2}', '{"a":NaN}'):
                p.write_text(text)
                with self.assertRaises(ValueError):
                    common.load(p)


if __name__ == '__main__':
    unittest.main()
