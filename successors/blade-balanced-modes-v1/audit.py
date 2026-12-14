"""Reconstruct the modal certificates with exact quartic quadrature."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
from math import factorial

from run import HERE, OWNER, need, read, replay_input


def boole_samples(a, b):
    """Exact integration through polynomial degree five."""
    return [(a + (b - a) * Q(i, 4), (b - a) * Q(weight, 90))
            for i, weight in enumerate((7, 32, 12, 32, 7))]


def independent_certificate(profile, n, trial):
    nodes = [Q(i, n) for i in range(n + 1)]
    need(len(trial) == n and all(type(v) is int and v > 0 for v in trial), "positive integer trial")
    image = [Q(0)] * n
    omitted_trace = Q(0)
    for lo, hi, density in profile:
        partition = [lo, *(x for x in nodes if lo < x < hi), hi]
        for a, b in pairwise(partition):
            for x, weight in boole_samples(a, b):
                active_count = min(int(x * n), n)
                responses = [(x - (nodes[i] + nodes[i + 1]) / 2) / n for i in range(active_count)]
                partial = x - nodes[active_count]
                if active_count < n:
                    responses.append(partial**2 / 2)
                field = sum(v * response for v, response in zip(trial, responses))
                for i, response in enumerate(responses):
                    image[i] += n * density * weight * field * response
                variance = Q(active_count, 12 * n**3) + partial**3 / 3 - n * partial**4 / 4
                omitted_trace += density * weight * variance
    return (sum(v * mv for v, mv in zip(trial, image, strict=True)) / sum(v * v for v in trial),
            max(mv / v for v, mv in zip(trial, image, strict=True)), omitted_trace)


def arctan_interval(x, terms):
    value = sum((-1)**k * x**(2 * k + 1) / (2 * k + 1) for k in range(terms))
    other = value + (-1)**terms * x**(2 * terms + 1) / (2 * terms + 1)
    return min(value, other), max(value, other)


def pi_check(pi):
    a0, a1 = arctan_interval(Q(1, 5), 20)
    b0, b1 = arctan_interval(Q(1, 239), 8)
    need(pi[0] < 16 * a0 - 4 * b1 < 16 * a1 - 4 * b0 < pi[1], "Machin pi enclosure")


def uniform_root_check(lo, hi):
    """Check the first root, unique between pi/2 and pi."""
    def residual(x):
        cos = sum((-1)**k * x**(2 * k) / factorial(2 * k) for k in range(13))
        cosh = sum(x**(2 * k) / factorial(2 * k) for k in range(13))
        tail = x**26 / factorial(26)
        cos_lo, cos_hi = cos - tail, cos
        cosh_hi = cosh + tail / (1 - x*x / (27 * 28))
        need(cos_hi < 0, "uniform root bracket above pi/2")
        return 1 + cos_lo * cosh_hi, 1 + cos_hi * cosh

    need(Q(11, 7) < lo < hi < 3 and residual(lo)[0] > 0 and residual(hi)[1] < 0,
         "analytic uniform first-root bracket")


def check_display(bounds, scale, squared_lower, squared_upper):
    lo, hi = (Q(value, scale) for value in bounds)
    step = Q(1, scale)
    need(lo >= 0 and lo**2 <= squared_lower < (lo + step)**2 and
         (hi - step)**2 < squared_upper <= hi**2, "outward display rounding")


def check(plan, data, freeze_pin):
    pi = list(map(Q, plan["pi_enclosure"]))
    pi_check(pi)
    beta_lo, beta_hi = Q("1.87510406"), Q("1.87510408")
    uniform_root_check(beta_lo, beta_hi)
    scale = data["display_units_per_hz_or_rpm"]
    need(data["study"] == plan["study"] and data["freeze_sha256"] == freeze_pin and
         scale == plan["display_scale"], "study identity")
    beam = read(OWNER / plan["beam_fixture"])
    section, = beam["segments"]
    stock, = beam["materials"]
    radius = section["r_inner_m"]
    span = section["r_outer_m"] - radius
    mu = section["chord_m"] * section["thickness_m"] * stock["density_kg_m3"]
    ei = stock["youngs_modulus_Pa"] * section["chord_m"] * section["thickness_m"]**3 / 12
    source = data["source"]
    for field, value in (("root_m", radius), ("span_m", span),
                         ("structural_line_density_kg_m", mu), ("flap_rigidity_N_m2", ei)):
        need(Q(source[field]) == value, f"independent SI property {field}")
    factor = ei / (mu * span**4)

    parent = read(OWNER / plan["parent_study"])
    selector = plan["profile_selector"]
    parent_row, = [row for row in parent["rows"] if all(row[k] == v for k, v in selector.items())]
    level = source["witness_zero_based_level"]
    selected = parent_row["levels"][level]
    attained = Q(selected["attained"])
    need(all(attained > Q(row["attained"]) if i < level else attained >= Q(row["attained"])
             for i, row in enumerate(parent_row["levels"])), "archived witness at highest attained level")
    cap = 2 * Q(parent["source"]["fixed_nonstructural_mass_kg"]) / (mu * span)
    need(Q(source["relative_trim_line_density_cap"]) == cap, "archived trim cap")
    pieces = list(pairwise(map(Q, selected["breakpoints"])))
    trim = list(map(Q, selected["density_fraction_of_cap"]))
    profiles = {"uniform": [(Q(0), Q(1), 1 + cap / 2)],
                "outboard_force_witness": [(a, b, 1 + cap * w) for (a, b), w in zip(pieces, trim, strict=True)],
                "complement": [(a, b, 1 + cap * (1 - w)) for (a, b), w in zip(pieces, trim, strict=True)]}
    need([row["profile"] for row in data["cases"]] == plan["profiles"], "all registered profiles")

    endpoints = {}
    for case in data["cases"]:
        name = case["profile"]
        profile = [tuple(map(Q, piece)) for piece in case["relative_line_density_pieces"]]
        need(profile == profiles[name], "exact inherited profile")
        need(profile[0][0] == 0 and profile[-1][1] == 1 and
             all(a < b and 1 <= m <= 1 + cap for a, b, m in profile) and
             all(b == c for (_, b, _), (c, _, _) in pairwise(profile)), "profile partition and cap")
        mass_moments = [Q(0)] * 3
        physical = [Q(0)] * 3
        trace = Q(0)
        for a, b, m in profile:
            for x, weight in boole_samples(a, b):
                for k in range(3):
                    mass_moments[k] += weight * m * x**k
                    physical[k] += mu * span * weight * m * (radius + span * x)**k
                trace += weight * m * (radius / span + x) * x*x / 2
        uniform_mass = (1 + cap / 2) * mu * span
        need(physical == [uniform_mass, uniform_mass * (radius + span / 2),
                          uniform_mass * (radius**2 + radius * span + span**2 / 3)],
             "independent SI mass, first radial moment and polar inertia")
        need(mass_moments == list(map(Q, case["normalized_mass_moments"])) and
             trace == Q(case["geometric_stiffness_trace"]), "mass moments and prestress trace")
        widths = []
        need([row["cells"] for row in case["stationary"]] == plan["curvature_cells"], "registered meshes")
        for row in case["stationary"]:
            ritz, upper, tail = independent_certificate(profile, row["cells"], row["positive_trial"])
            need((ritz, upper, tail) == tuple(Q(row[field]) for field in
                 ("ritz_lower", "compression_upper", "omitted_trace")), "independent operator certificate")
            lo, hi = map(Q, row["inverse_frequency_squared"])
            need(0 < lo == ritz <= upper <= hi == upper + tail and tail >= 0, "continuum enclosure")
            if name == "uniform":
                mass = 1 + cap / 2
                need(lo <= mass / beta_hi**4 < mass / beta_lo**4 <= hi, "analytic uniform frequency enclosed")
            check_display(row["frequency_hz_display_units"], scale,
                          factor / (4 * pi[1]**2 * hi), factor / (4 * pi[0]**2 * lo))
            widths.append(hi - lo)
        need(all(b < a for a, b in pairwise(widths)), "both meshes tighten the enclosure")
        endpoints[name] = (lo, hi, trace)

    order = sorted(endpoints, key=lambda name: endpoints[name][0], reverse=True)
    need([(row["slower"], row["faster"]) for row in data["separations"]] == list(pairwise(order)),
         "complete adjacent comparisons")
    for row in data["separations"]:
        low_slow, _, trace = endpoints[row["slower"]]
        _, high_fast, _ = endpoints[row["faster"]]
        gap = low_slow / high_fast - 1
        need(row["stationary_order_certified"] == (gap > 0), "strict stationary ordering")
        if gap > 0:
            limit = Q(row["kappa_strict_upper"])
            need(limit * trace == gap, "strict steady-spin stiffness margin")
            check_display(row["strict_rpm_upper_display_units"], scale,
                          limit * 900 * factor / pi[1]**2, limit * 900 * factor / pi[0]**2)
        else:
            need("kappa_strict_upper" not in row and "strict_rpm_upper_display_units" not in row,
                 "preserve indeterminate comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    check(plan, replay_input(plan, args.freeze_sha256, args.study_sha256), args.freeze_sha256)
    print("PASS: independent certificates, uniform root, exact mass moments and steady-spin margins")
