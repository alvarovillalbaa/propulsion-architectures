from fractions import Fraction as Q
import unittest

from audit import local_trial, pi_control
from certificate import band_defect, basis, density_and_tension, exact_trial, k_interval, pair_orders


def multiply(a, b):
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


class SteadySpinTests(unittest.TestCase):
    def test_constant_trial_energies(self):
        profile = [(Q(0), Q(1), Q(1))]
        result = exact_trial(density_and_tension(profile, Q(0)), [Q(1)], multiply)
        self.assertEqual([result["bending"], result["geometric"], result["mass"]], [Q(1), Q(1, 15), Q(1, 20)])
        self.assertEqual(result["residual_squared"], local_trial(profile, Q(0), [Q(1)])[-1])

    def test_non_aligned_mass_pieces(self):
        profile = [(Q(0), Q(2, 7), Q(4, 3)), (Q(2, 7), Q(1), Q(1))]
        curvature = [Q(2), Q(-3), Q(1, 7)]
        eta = Q(1, 9)
        result = exact_trial(density_and_tension(profile, eta), curvature, multiply)
        self.assertEqual(local_trial(profile, eta, curvature),
                         tuple(result[k] for k in ("bending", "geometric", "mass", "residual_squared")))

    def test_convex_residual_uses_both_endpoints(self):
        trial = {"bending": Q(1), "geometric": Q(1), "mass": Q(4),
                 "residual_squared": list(map(Q, (25, -10, 1)))}
        self.assertEqual(band_defect(trial, [Q(0), Q(7)], Q(1, 4)), Q(25, 32))
        self.assertIsNone(band_defect(trial, [Q(0), Q(7)], Q(1, 2)))

    def test_comparison_at_common_speed(self):
        nonoverlap_at_common_k = {
            "a": {"bending": Q(1), "geometric": Q(8), "mass": Q(1), "uniform_squared_defect": Q(1, 4)},
            "b": {"bending": Q(2), "geometric": Q(8), "mass": Q(1), "uniform_squared_defect": Q(1, 2)},
        }
        intervals = [Q(0), Q(9)]
        pair, = pair_orders(nonoverlap_at_common_k, intervals, ["a", "b"])
        self.assertEqual(pair["second_minus_first_squared"], [Q(1, 2), Q(5, 4)])
        self.assertEqual(pair["slower"], "a")
        reversed_pair, = pair_orders(nonoverlap_at_common_k, intervals, ["b", "a"])
        self.assertEqual(reversed_pair["slower"], "a")
        nonoverlap_at_common_k["b"]["uniform_squared_defect"] = Q(1)
        indeterminate, = pair_orders(nonoverlap_at_common_k, intervals, ["a", "b"])
        self.assertIsNone(indeterminate["slower"])

    def test_basis_and_pi_constants(self):
        self.assertEqual(basis(3), [[1], [-1, 2], [1, -6, 6], [-1, 12, -30, 20]])
        pi = [Q("3.14159265358979323846"), Q("3.14159265358979323847")]
        pi_control(pi)
        self.assertEqual(k_interval(Q(30), Q(60), pi, Q(2)), [pi[0]**2/2, 2*pi[1]**2])
