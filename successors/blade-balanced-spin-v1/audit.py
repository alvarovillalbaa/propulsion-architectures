"""Check each saved Temple margin by local polynomial propagation."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, pairwise, zip_longest
from math import comb

from run import HERE, OWNER, need, read, replay_input


def translate(coefficients, right):
    return [(-1)**j * sum(coefficients[i] * comb(i, j) * right**(i-j)
                          for i in range(j, len(coefficients))) for j in range(len(coefficients))]


def integral_product(first, second, weights):
    return sum(a * b * weights[i+j] for i, a in enumerate(first) for j, b in enumerate(second) if a and b)


def fields_at_left(coefficients, width):
    return sum(coefficient * width**i for i, coefficient in enumerate(coefficients))


def local_trial(profile, eta, g):
    """Use y=right−x and differential identities with right-edge data."""
    gp = [Q(0), *(c / (i+1) for i, c in enumerate(g))]
    gu = [Q(0), *(c / (i+1) for i, c in enumerate(gp))]
    length = len(g)
    axial_at_right = mass_at_right = shear_at_right = geo_at_right = Q(0)
    bend = mass = geo = Q(0)
    segments = []
    for left, right, density in reversed(profile):
        width = right - left
        powers = [width**j / j for j in range(1, 2*length + 8)]
        curvature = translate(g, right)
        slope = translate(gp, right)
        deflection = translate(gu, right)
        tension = [axial_at_right, density * (eta + right), -density / 2]
        # F_yy = m u and G_y = N u', with known fields at the right.
        f = [mass_at_right, shear_at_right, *(density * u / ((i+1)*(i+2)) for i, u in enumerate(deflection))]
        n_times_slope = [Q(0)] * (len(slope) + 2)
        for i, t in enumerate(tension):
            for j, s in enumerate(slope):
                n_times_slope[i+j] += t*s
        c = [geo_at_right, *(v / (i+1) for i, v in enumerate(n_times_slope))]
        axial_at_right = fields_at_left(tension, width)
        mass_at_right = fields_at_left(f, width)
        shear_at_right = sum(i * v * width**(i-1) for i, v in enumerate(f) if i)
        geo_at_right = fields_at_left(c, width)
        bend += integral_product(curvature, curvature, powers)
        mass += density * integral_product(deflection, deflection, powers)
        geo += integral_product(slope, n_times_slope, powers)
        segments.append((curvature, f, c, powers))

    residual = [Q(0)] * 3
    for curvature, f, c, powers in segments:
        u0 = [bend * a - mass * b for a, b in zip_longest(f, curvature, fillvalue=0)]
        u1 = [geo * a - mass * b for a, b in zip(f, c, strict=True)]
        residual[0] += integral_product(u0, u0, powers)
        residual[1] += 2 * integral_product(u0, u1, powers)
        residual[2] += integral_product(u1, u1, powers)
    return bend, geo, mass, residual


def pi_control(bounds):
    def alternating(n, denominator):
        total = sum((-1)**k * Q(1, (2*k+1)*denominator**(2*k+1)) for k in range(n))
        return total, total + Q(1, (2*n+1)*denominator**(2*n+1))

    a, b = alternating(20, 5)
    c, d = alternating(8, 239)
    need(bounds[0] < 16*a - 4*d < 16*b - 4*c < bounds[1], "Machin pi enclosure")


def check(plan, result, freeze_pin):
    profiles = plan["profiles"]
    pi = list(map(Q, plan["pi_enclosure"]))
    pi_control(pi)
    need(result["study"] == plan["study"] and result["freeze_sha256"] == freeze_pin, "study identity")
    scale = plan["display_units_per_hz"]
    need(result["display_units_per_hz"] == scale, "registered units")
    parent = read(OWNER / plan["parent_result"])
    beam = read(OWNER / plan["beam_fixture"])
    section, = beam["segments"]
    material, = beam["materials"]
    span = section["r_outer_m"] - section["r_inner_m"]
    root = section["r_inner_m"]
    area = section["chord_m"] * section["thickness_m"]
    line_density = area * material["density_kg_m3"]
    rigidity = material["youngs_modulus_Pa"] * area * section["thickness_m"]**2 / 12
    eta = root / span
    factor = rigidity / (line_density * span**4)
    source = result["source"]
    need([Q(source[key]) for key in ("span_m", "root_m", "structural_line_density_kg_m", "flap_rigidity_N_m2")]
         == [span, root, line_density, rigidity], "independent SI geometry and stock")
    need(source["fixture_rpm"] == beam["rpm"] == plan["primary_fixture_rpm"], "fixture speed identity")
    need(Q(source["relative_trim_line_density_cap"]) == Q(parent["source"]["relative_trim_line_density_cap"]),
         "inherited trim cap")

    betas = {}
    line_profiles = {}
    stationary_display = {}
    for case in parent["cases"]:
        name = case["profile"]
        profile = [tuple(map(Q, piece)) for piece in case["relative_line_density_pieces"]]
        m = sum(line_density*span*d*(b-a) for a, b, d in profile)
        moment = sum(line_density*span**2*d*((eta+b)**2-(eta+a)**2)/2 for a, b, d in profile)
        inertia = sum(line_density*span**3*d*((eta+b)**3-(eta+a)**3)/3 for a, b, d in profile)
        need((m, moment/m, inertia) == (Q("0.34992"), Q("0.275"), Q("0.0323676")), "independent SI invariants")
        beta = sum(d*(b**4-a**4)/12 for a, b, d in profile) - Q(case["stationary"][-1]["ritz_lower"])
        need(beta == Q(result["second_inverse_upper"][name]) and beta > 0, "second inverse eigenvalue bound")
        betas[name] = beta
        line_profiles[name] = profile
        stationary_display[name] = case["stationary"][-1]["frequency_hz_display_units"]

    def inspect(data, left, right, degree, point=False):
        need(list(map(Q, data["rpm"])) == [left, right] and data["degree"] == degree, "scheduled rpm and degree")
        k0, k1 = [(n*p)**2 / (900*factor) for n, p in ((left, pi[0]), (right, pi[1]))]
        need(list(map(Q, data["kappa"])) == [k0, k1], "outward kappa coverage")
        need(set(data["profiles"]) == set(profiles), "all mass profiles present")
        bounds = {}
        for name in profiles:
            row = data["profiles"][name]
            g = list(map(Q, row["curvature"]))
            need(len(g) == degree+1, "registered polynomial span")
            p, z, m, squared = local_trial(line_profiles[name], eta, g)
            need(p > 0 and m > 0 and z >= 0, "positive trial forms")
            need([p, z, m] == [Q(row[key]) for key in ("bending", "geometric", "mass")],
                 "independent energy reconstruction")
            need(squared == list(map(Q, row["residual_squared"])), "independent residual reconstruction")
            a0, a1 = p + k0*z, p + k1*z
            beta = betas[name]
            loss = None
            if m > a1*beta:
                q0, q1, q2 = squared
                need(q0 >= 0 and q2 >= 0 and q1*q1 <= 4*q0*q2, "squared residual convexity")
                largest = max(q0 + k*q1 + k*k*q2 for k in (k0, k1))
                loss = largest / (m*m*(m - a1*beta))
            reported = row["uniform_squared_defect"]
            need(loss == (None if reported is None else Q(reported)), "uniform Temple defect")
            bounds[name] = (a0/m, a1/m, loss)
            if point:
                lo, hi = row["frequency_hz_display_units"]
                step = Q(1, scale)
                lo, hi = Q(lo, scale), Q(hi, scale)
                lower = Q(0) if loss is None else max(Q(0), a0/m - loss)
                lower = lower * factor / (4*pi[1]**2)
                upper = a1*factor / (4*m*pi[0]**2)
                need(lo**2 <= lower < (lo+step)**2 and (hi-step)**2 < upper <= hi**2,
                     "outward Hz display")
                if left == 0:
                    old_lo, old_hi = [Q(x, scale) for x in stationary_display[name]]
                    need(old_lo <= hi and lo <= old_hi, "stationary enclosure overlap")

        pairs = list(combinations(profiles, 2))
        need([tuple(row["profiles"]) for row in data["pair_orders"]] == pairs, "all pair decisions")
        unresolved = False
        for row in data["pair_orders"]:
            a, b = row["profiles"]
            a0, a1, da = bounds[a]
            b0, b1, db = bounds[b]
            left_gap, right_gap = b0-a0, b1-a1
            lower = None if db is None else min(left_gap, right_gap) - db
            upper = None if da is None else max(left_gap, right_gap) + da
            reported = [None if v is None else Q(v) for v in row["second_minus_first_squared"]]
            need(reported == [lower, upper], "same-speed squared frequency difference")
            if lower is not None and lower > 0:
                need(row["slower"] == a, "pair order increasing")
            elif upper is not None and upper < 0:
                need(row["slower"] == b, "pair order decreasing")
            else:
                need(row["slower"] is None, "indeterminate pair order preserved")
                unresolved = True
        return unresolved

    roles = [(rpm, d) for rpm in plan["point_rpm"] for d in plan["point_curvature_degrees"]]
    for data, (rpm, degree) in zip(result["points"], roles, strict=True):
        inspect(data, rpm, rpm, degree, point=True)

    bands = iter(result["bands"])
    leaves = []
    scheduled = [(Q(a), Q(b), 0) for a, b in pairwise(plan["band_rpm_edges"])]
    while scheduled:
        lo, hi, depth = scheduled.pop(0)
        data = next(bands)
        unresolved = inspect(data, lo, hi, plan["band_curvature_degree"])
        split = unresolved and depth < plan["max_band_bisection_depth"]
        need(data["depth"] == depth and data["split"] is split, "frozen subdivision decision")
        if split:
            middle = (lo + hi) / 2
            scheduled[0:0] = [(lo, middle, depth+1), (middle, hi, depth+1)]
        else:
            leaves.append((lo, hi, unresolved))
    need(next(bands, None) is None and all(b == c for (_, b, _), (c, _, _) in pairwise(leaves)),
         "complete gapless set of leaf bands")
    return {"point_profile_certificates": len(roles)*len(profiles),
            "band_profile_certificates": len(result["bands"])*len(profiles),
            "leaf_bands": len(leaves), "indeterminate_leaf_bands": sum(c for _, _, c in leaves)}


if __name__ == "__main__":
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    data = replay_input(plan, args.freeze_sha256, args.study_sha256)
    print(json.dumps(check(plan, data, args.freeze_sha256), sort_keys=True))
