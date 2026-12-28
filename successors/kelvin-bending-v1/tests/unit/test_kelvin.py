"""T1 form identities and T2 noncommuting infinite-dimensional controls."""
from fractions import Fraction as Q
import math
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import audit
import kernel
import record
import source


def block_norm_squared(t, alpha, tau):
    # A=diag(1/4,1/9), N=[[.2,.1],[.1,.2]] plus compact-zero tails.
    nu = math.sqrt(t)
    h = [[1-t/4+1j*nu*(alpha/4+.8*tau), -1j*nu*.1*tau],
         [-1j*nu*.1*tau, 1-t/9+1j*nu*(alpha/9+.8*tau)]]
    determinant = h[0][0]*h[1][1]-h[0][1]*h[1][0]
    E = [[h[1][1]/determinant-1, -h[0][1]/determinant],
         [-h[1][0]/determinant, h[0][0]/determinant-1]]
    trace = sum(abs(v)**2 for row in E for v in row)
    det2 = abs(E[0][0]*E[1][1]-E[0][1]*E[1][0])**2
    block = (trace+math.sqrt(max(0, trace*trace-4*det2)))/2
    # Tail lambda_j=16,25,..., N_j=0. Rayleigh error decreases to the floor
    # below lambda=16; at the tested t all tail frequencies stay subcritical.
    tail = float(kernel.rayleigh(Q(16), Q(str(t)), Q(str(alpha)), Q(str(tau))))
    return max(block, tail)


class KelvinTests(unittest.TestCase):
    def parts(self):
        return [{'a': Q(0), 'b': Q(2), 'B': Q(5), 'mu': Q(3)}]

    def test_uniform_trace(self):
        self.assertEqual(kernel.centrifugal_trace(self.parts(), Q(1)), Q(3, 5)*(Q(8, 6)+Q(16, 8)))

    def test_fubini_uniform(self):
        self.assertEqual(kernel.centrifugal_trace(self.parts(), Q(1)), audit.trace(self.parts(), Q(1)))

    def test_split_invariance(self):
        split = [{'a': Q(0), 'b': Q(1), 'B': Q(5), 'mu': Q(3)}, {'a': Q(1), 'b': Q(2), 'B': Q(5), 'mu': Q(3)}]
        self.assertEqual(kernel.centrifugal_trace(split, Q(1)), kernel.centrifugal_trace(self.parts(), Q(1)))

    def test_graded_fubini(self):
        parts = [{'a': Q(0), 'b': Q(1, 3), 'B': Q(7), 'mu': Q(2)}, {'a': Q(1, 3), 'b': Q(2), 'B': Q(1, 5), 'mu': Q(9)}]
        self.assertEqual(kernel.centrifugal_trace(parts, Q(4)), audit.trace(parts, Q(4)))

    def test_zero_radius(self):
        self.assertEqual(kernel.centrifugal_trace(self.parts(), Q(0)), Q(6, 5))

    def test_exact_root(self):
        self.assertEqual(kernel.root_interval(Q(9, 16)), [Q(3, 4)]*2)

    def test_irrational_roots(self):
        a, b = kernel.root_interval(2)
        self.assertLessEqual(a*a, 2)
        self.assertGreaterEqual(b*b, 2)
        c, d = audit.roots(2)
        self.assertTrue(a <= c <= d <= b)

    def test_tiny_root(self):
        a, b = kernel.root_interval(Q(1, 2**300))
        self.assertEqual(a, 0)
        self.assertGreater(b*b, Q(1, 2**300))

    def test_root_domain(self):
        for args in [(-1,), (1, 0), (1, False)]:
            with self.assertRaises(ValueError):
                kernel.root_interval(*args)

    def test_modal_normalization(self):
        for lam in [Q(3), Q(17, 5), Q(9)]:
            for alpha in [Q(0), Q(1, 3), Q(10)]:
                for tau in [Q(0), Q(2, 7)]:
                    self.assertEqual(kernel.rayleigh(lam, Q(1), alpha, tau), audit.modal(lam, Q(1), alpha, tau))

    def test_modal_decreases(self):
        for alpha in [Q(0), Q(1), Q(10)]:
            for tau in [Q(0), Q(1, 10), Q(2)]:
                vals = [kernel.rayleigh(lam, 1, alpha, tau) for lam in [Q(3, 2), Q(2), Q(3), Q(30), Q(3000)]]
                self.assertTrue(all(a > b for a, b in zip(vals, vals[1:])))

    def test_corner_envelopes(self):
        result = kernel.enclose([3, 5], 1, [0, 2], [Q(1, 100), Q(1, 10)], 0)
        for lam in [Q(3), Q(7, 2), Q(5)]:
            for a in [Q(0), Q(1), Q(2)]:
                for tau in [Q(1, 100), Q(1, 20), Q(1, 10)]:
                    f = kernel.rayleigh(lam, 1, a, tau)
                    self.assertLessEqual(result['best_squared_error_interval'][0], f)
                    self.assertGreaterEqual(result['worst_squared_error_interval'][1], f)

    def test_flat_rate_at_twice_forcing(self):
        for a, tau in [(0, 0), (1, Q(1, 10)), (100, 10)]:
            self.assertEqual(kernel.rayleigh(2, 1, a, tau), 1)

    def test_zero_material_exact_mass(self):
        r = kernel.enclose([4, 5], 1, [0, 2], [0, 0], Q(9, 10))
        vals = [[(Q(1)+a*a)/((lam-1)**2+a*a) for a in [Q(0), Q(2)]] for lam in [Q(5), Q(4)]]
        self.assertEqual(r['worst_squared_error_interval'], [max(v) for v in vals])
        self.assertEqual(r['best_squared_error_interval'], [min(v) for v in vals])
        self.assertEqual(r['perturbation_norm_squared_upper'], 0)

    def test_zero_spin_has_no_defect(self):
        r = kernel.enclose([4, 5], 1, [0, 2], [Q(1, 100), Q(1, 10)], 0)
        self.assertEqual(r['worst_squared_error_interval'], r['rayleigh_worst_squared_error_interval'])
        self.assertEqual(r['perturbation_norm_squared_upper'], 0)

    def test_static_identity(self):
        r = kernel.enclose([4, 5], 0, [0, 2], [1, 2], Q(9, 10))
        self.assertEqual(r['worst_squared_error_interval'], [0, 0])
        self.assertEqual(r['best_squared_error_interval'], [0, 0])

    def test_no_viscosity_preserves_unavailable(self):
        r = kernel.enclose([4, 5], 9, [0, 2], [0, 0], Q(1, 2))
        self.assertIsNone(r['worst_squared_error_interval'])
        self.assertEqual(kernel.decision(r, Q(1, 10)), 'NOT_BELOW_FIRST_MODE')

    def test_crossing_retained_separately(self):
        r = kernel.enclose([4, 5], Q(9, 2), [0, 2], [Q(1, 10), 1], Q(1, 2))
        self.assertEqual(r['separation'], 'SEPARATION_UNRESOLVED')
        self.assertEqual(r['response_status'], 'POSITIVE_VISCOSITY_INVERTIBLE')

    def test_noncommuting_abstract_model(self):
        for a in [0, .5, 2]:
            for tau in [.01, .1, .5]:
                r = kernel.enclose([4, 4], 1, [Q(str(a))]*2, [Q(str(tau))]*2, Q(3, 10))
                actual = block_norm_squared(1, a, tau)
                self.assertLessEqual(float(r['worst_squared_error_interval'][0]), actual+1e-12)
                self.assertGreaterEqual(float(r['worst_squared_error_interval'][1]), actual-1e-12)

    def test_noncommuting_resonance_extension(self):
        r = kernel.enclose([4, 4], 4, [0, 1], [Q(1, 10), Q(1, 2)], Q(3, 10))
        for a in [0, .5, 1]:
            for tau in [.1, .2, .5]:
                actual = block_norm_squared(4, a, tau)
                self.assertLessEqual(float(r['best_squared_error_interval'][0]), actual)
                self.assertGreaterEqual(float(r['worst_squared_error_interval'][1]), actual)

    def test_audit_containment(self):
        for t in [Q(0), Q(1), Q(9, 2), Q(9)]:
            for taus in [[0, 0], [Q(1, 100), Q(1, 10)]]:
                r = kernel.enclose([4, 5], t, [0, 2], taus, Q(3, 10))
                v = audit.bound([4, 5], t, [0, 2], taus, Q(3, 10))
                for name in ['worst_squared_error_interval', 'best_squared_error_interval']:
                    if r[name] is None:
                        self.assertIsNone(v[name])
                    else:
                        self.assertTrue(r[name][0] <= v[name][0] <= v[name][1] <= r[name][1])

    def test_high_mode_floor(self):
        floor = kernel.floor_squared(1, Q(1, 10))
        self.assertEqual(floor, Q(1, 101))
        self.assertGreater(kernel.rayleigh(1000000, 1, 0, Q(1, 10)), floor)

    def test_floor_can_refute_above_first_mode(self):
        r = kernel.enclose([4, 5], 9, [0, 2], [1, 2], Q(1, 2))
        self.assertEqual(kernel.decision(r, Q(1, 10)), 'ALL_RATE_UNIFORM_BUDGET_REFUTED')

    def test_every_and_some_pair_distinction(self):
        r = kernel.enclose([10000, 10000], 1, [0, 0], [0, Q(1, 10)], 0)
        self.assertEqual(kernel.decision(r, Q(1, 20)), 'SOME_RATE_UNIFORM_BUDGET_REFUTED')

    def test_bad_form_domain(self):
        for args in [([0, 1], 0, [0, 0], [0, 0], 0), ([4, 5], -1, [0, 0], [0, 0], 0),
                     ([4, 5], 1, [2, 1], [0, 0], 0), ([4, 5], 1, [0, 0], [-1, 0], 0),
                     ([4, 5], 1, [0, 0], [0, 0], 1)]:
            with self.assertRaises(ValueError):
                kernel.enclose(*args)

    def test_source_metadata_admission(self):
        mass, spectrum = source.accepted()
        self.assertEqual((len(mass['rows']), len(mass['decisions']), len(spectrum['operators'])), (624, 1872, 17))

    def test_protocol_complete_cards(self):
        p = record.load(HERE/'protocol.json')
        self.assertEqual((len(p['mass_cards']), len(p['material_cards']), len(p['relative_energy_error_budgets'])), (4, 3, 3))
        self.assertEqual(p['root_bits'], 80)

    def test_strict_duplicate_json(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')

    def test_card_gap_refused(self):
        with self.assertRaises(ValueError):
            source.sections({'root_radius_m': '0', 'sections': [{'a':'1','b':'2','B':'1','mu':'1'}]})


if __name__ == '__main__':
    unittest.main()
