from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import driver
import model
import record


def unit_mesh(q=None):
    return [{'a': F(0), 'b': F(1), 'B': F(1), 'mu': F(1), 'radius': F(0), 'q': [F(1)] if q is None else list(map(F, q))}]


class HarmonicTests(unittest.TestCase):
    def states(self, mesh, p=4, omega2=F(0), nu2=F(0)):
        a, b = model.forms(mesh, p), audit.forms(mesh, p)
        self.assertEqual(driver.matrix_digest(a), driver.matrix_digest(b))
        x, y = model.state(mesh, a, omega2, nu2), audit.state(mesh, b, omega2, nu2)
        self.assertEqual(x['x'], y['x'])
        self.assertEqual((x['norm2'], x['residual2']), (y['norm2'], y['residual2']))
        return a, x

    def test_uniform_exact_static_energy(self):
        form, state = self.states(unit_mesh())
        self.assertEqual(state['norm2'], F(1, 20))
        self.assertEqual(state['residual2'], 0)

    def test_uniform_exact_tip(self):
        form, state = self.states(unit_mesh())
        value = sum(x * sum(poly[0][0]) for x, poly in zip(state['x'], form['basis']))
        self.assertEqual(value, F(1, 8))

    def test_coarse_residual_not_hidden(self):
        form, state = self.states(unit_mesh(), p=2)
        self.assertGreater(state['residual2'], 0)
        self.assertLess(state['norm2'], F(1, 20))
        self.assertGreaterEqual(state['norm2'] + state['residual2'], F(1, 20))

    def test_manufactured_dynamic_exact(self):
        q = [143, -468, F(3269, 10), F(82, 5), F(222, 5), F(-298, 5), F(209, 10)]
        mesh = unit_mesh(q)
        form, state = self.states(mesh, p=5, omega2=F(1), nu2=F(1, 10))
        self.assertEqual(state['residual2'], 0)
        bs = audit.shape(mesh, 5, 0, F(1, 2), 0)
        self.assertEqual(sum(x * v for x, v in zip(state['x'], bs)), F(1, 64))

    def test_free_tip_residual_included(self):
        mesh = unit_mesh([0])
        a, b = model.forms(mesh, 1), audit.forms(mesh, 1)
        self.assertEqual(model.residual(mesh, a, [F(2)], F(0), F(0)), 4)
        self.assertEqual(audit.residual(b, [F(2)], F(0), F(0)), 4)

    def test_interface_residual_included(self):
        mesh = unit_mesh([0])
        mesh[0]['b'] = F(1, 2)
        mesh.append(dict(mesh[0], a=F(1, 2), b=F(1), B=F(2)))
        a, b = model.forms(mesh, 1), audit.forms(mesh, 1)
        self.assertEqual(model.residual(mesh, a, [F(2), F(2)], F(0), F(0)), 6)
        self.assertEqual(audit.residual(b, [F(2), F(2)], F(0), F(0)), 6)

    def test_stepped_geometry_forms(self):
        mesh = unit_mesh()
        mesh[0]['b'] = F(1, 2)
        mesh.append(dict(mesh[0], a=F(1, 2), b=F(1), B=F(3), mu=F(2)))
        self.states(mesh, p=2, omega2=F(2), nu2=F(1, 10))

    def test_rotating_response(self):
        self.states(unit_mesh(), p=4, omega2=F(2), nu2=F(1))

    def test_nonzero_load_error_bound(self):
        mesh = unit_mesh()
        form, st = self.states(mesh, p=6)
        dy = model.state(mesh, form, F(0), F(1))
        lo, hi = driver.relative(st, dy, F(1), F(12))
        self.assertGreater(lo, 0)
        self.assertLessEqual(hi, F(1, 11))
        self.assertLessEqual(lo, hi)

    def test_zero_frequency_exact_identity(self):
        form, st = self.states(unit_mesh(), p=2)
        self.assertGreater(st['residual2'], 0)
        self.assertEqual(driver.relative(st, st, F(0), F(12)), (0, 0))

    def test_noncoercive_shift_refused(self):
        with self.assertRaises(ValueError):
            model.state(unit_mesh(), model.forms(unit_mesh(), 2), F(0), F(100))

    def test_root_exact(self):
        self.assertEqual(driver.root(F(9, 16)), (F(3, 4), F(3, 4)))

    def test_root_outward(self):
        lo, hi = driver.root(F(2))
        self.assertLessEqual(lo * lo, 2)
        self.assertGreaterEqual(hi * hi, 2)
        self.assertLessEqual(hi - lo, F(1, 2**64))

    def test_negative_root_refused(self):
        with self.assertRaises(AssertionError):
            driver.root(F(-1))

    def test_binary_digest_digit_guard(self):
        self.assertEqual(record.digest([F(10**5000, 3)]), record.digest([F(2 * 10**5000, 6)]))
        self.assertNotEqual(record.digest([F(10**5000, 3)]), record.digest([F(-10**5000, 3)]))

    def test_clamped_basis(self):
        mesh = unit_mesh()
        for derivative in [0, 1]:
            self.assertTrue(all(v == 0 for v in audit.shape(mesh, 6, 0, F(0), derivative)))

    def test_basis_C1_at_interface(self):
        mesh = unit_mesh()
        mesh[0]['b'] = F(1, 2)
        mesh.append(dict(mesh[0], a=F(1, 2), b=F(1)))
        for derivative in [0, 1]:
            self.assertEqual(audit.shape(mesh, 4, 0, F(1, 2), derivative), audit.shape(mesh, 4, 1, F(1, 2), derivative))

    def test_material_load_boundary_union(self):
        card = {'root_radius_m': '0', 'sections': [{'a': '0', 'b': '1', 'B': '1', 'mu': '1'}]}
        load = [{'a': '0', 'b': '1/3', 'q0': '0', 'q1': '1'}, {'a': '1/3', 'b': '1', 'q0': '1', 'q1': '0'}]
        self.assertEqual(len(record.mesh(card, load)), 2)

    def test_negative_load_refused(self):
        card = {'root_radius_m': '0', 'sections': [{'a': '0', 'b': '1', 'B': '1', 'mu': '1'}]}
        with self.assertRaises(AssertionError):
            record.mesh(card, [{'a': '0', 'b': '1', 'q0': '-1', 'q1': '1'}])

    def test_quadrature_moments(self):
        q = audit.quadrature(19)
        for k in range(19):
            self.assertEqual(sum(w * x**k for x, w in q), F(1, k + 1))

    def test_zero_load_absolute_response(self):
        form, state = self.states(unit_mesh([0]), p=2, omega2=F(1), nu2=F(1, 10))
        self.assertEqual((state['norm2'], state['residual2']), (0, 0))

    def test_load_scaling_relative_error(self):
        mesh, scaled = unit_mesh(), unit_mesh([7])
        a, b = model.forms(mesh, 4), model.forms(scaled, 4)
        sa, sb = model.state(mesh, a, F(0), F(0)), model.state(scaled, b, F(0), F(0))
        da, db = model.state(mesh, a, F(0), F(1)), model.state(scaled, b, F(0), F(1))
        la, ha = driver.relative(sa, da, F(1), F(12))
        lb, hb = driver.relative(sb, db, F(1), F(12))
        self.assertLess(abs(la - lb), F(1, 10**15))
        self.assertLess(abs(ha - hb), F(1, 10**15))

    def test_strict_budget_predicates(self):
        self.assertEqual(driver.classify(F(1), F(1), F(1)), 'SOURCE_PATTERN_BUDGET_CERTIFIED')
        self.assertEqual(driver.classify(F(1), F(2), F(1)), 'SOURCE_PATTERN_BUDGET_UNRESOLVED')
        self.assertEqual(driver.classify(F(2), F(3), F(1)), 'SOURCE_PATTERN_BUDGET_REFUTED')

    def test_no_continuum_gate_from_Ritz_pivot(self):
        with self.assertRaises(AssertionError):
            driver.relative({'x': [F(1)], 'A': [[F(1)]], 'norm2': F(1), 'residual2': F(0)},
                {'x': [F(2)], 'residual2': F(0)}, F(2), F(1))


if __name__ == '__main__':
    unittest.main()
