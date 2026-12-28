from fractions import Fraction as Q
import unittest

from audit import independent_certificate, pi_check, uniform_root_check
from modes import certificate, compressed_matrix, outward_sqrt, spin_prefix


class ModeCertificates(unittest.TestCase):
    def test_one_cell_exact(self):
        profile = [(Q(0), Q(1), Q(1))]
        self.assertEqual(compressed_matrix(profile, 1), [[Q(1, 20)]])
        result = certificate(profile, 1, 2, 100)
        self.assertEqual(result["inverse_frequency_squared"], [Q(1, 20), Q(1, 12)])
        self.assertEqual(result["omitted_trace"], Q(1, 30))

    def test_non_aligned_discontinuity(self):
        profile = [(Q(0), Q(1, 5), Q(1)), (Q(1, 5), Q(1), Q(7, 6))]
        proof = certificate(profile, 4, 6, 1000000)
        self.assertEqual(independent_certificate(profile, 4, proof["positive_trial"]),
                         (proof["ritz_lower"], proof["compression_upper"], proof["omitted_trace"]))

    def test_square_root_outward(self):
        self.assertEqual(outward_sqrt(Q(1, 9), Q(4, 9), 3), [1, 2])
        self.assertEqual(outward_sqrt(Q(1, 3), Q(2, 3), 10), [5, 9])

    def test_reference_constants(self):
        pi_check((Q("3.14159265358979323846"), Q("3.14159265358979323847")))
        uniform_root_check(Q("1.87510406"), Q("1.87510408"))
        with self.assertRaises(ValueError):
            uniform_root_check(Q("1.874"), Q("1.875"))

    def test_unresolved_overlapping_intervals(self):
        def case(name, low, high):
            return {"profile": name, "geometric_stiffness_trace": Q(1),
                    "stationary": [{"inverse_frequency_squared": [Q(low), Q(high)]}]}

        result = spin_prefix(case("a", 2, 3), case("b", 1, 2), 10, (Q(3), Q(4)), Q(1))
        self.assertEqual(result, {"slower": "a", "faster": "b", "stationary_order_certified": False})
