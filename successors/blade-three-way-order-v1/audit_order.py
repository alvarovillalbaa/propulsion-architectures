"""Reintegrate continuous and point certificates in local coordinates."""

from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise

from audit_joint import margin
from audit_shared import check_cover, pi_control
from run_joint import need


def audit(plan, bound, roles, saved, marker):
    prior, (_, geometry, models, steady, roots), _ = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    span = geometry["span_m"]
    ei = geometry["flap_rigidity_N_m2"]
    eta = geometry["root_m"] / span
    scale = ei / (geometry["structural_line_density_kg_m"] * span**4)
    ppm = prior["fraction_scale"]
    common = tuple(map(Q, plan["common_rigidity_factor"]))
    speed = tuple(map(Q, plan["speed_domain_rpm"]))
    profiles = steady["profiles"]
    adjacent = list(pairwise(profiles))
    outer = profiles[0], profiles[-1]
    counts = Counter()
    need(all(saved[k] == v for k, v in marker.items()) and saved["profiles"] == profiles,
         "same frozen identity and complete profile set")

    def check_point_search(point, box, material, joint, adjacent_swaps, compare):
        trials = iter(point["outer_search"])
        maximum = plan["maximum_point_joint_ppm"]

        def verify(j):
            proof = next(trials, None)
            need(proof is not None and type(proof["joint_ppm"]) is int and proof["joint_ppm"] == j,
                 "recorded registered point scatter")
            return compare(proof, outer, box, material, j)

        low_sign, high_sign = verify(joint), verify(maximum)
        lower = joint if low_sign == 1 else None
        upper = maximum if high_sign == -1 else None
        if lower is not None and upper is not None:
            while upper - lower > 1:
                middle = (upper + lower) // 2
                sign = verify(middle)
                if sign == 0:
                    break
                if sign > 0:
                    lower = middle
                else:
                    upper = middle
        need(next(trials, None) is None, "no additional adaptive probes")
        if adjacent_swaps != [-1, -1]:
            upper = None
        need((point["excluded_through_joint_ppm"], point["attainable_at_joint_ppm"]) == (lower, upper),
             "strict exclusion and simultaneous feasibility bracket")
        return lower, upper

    findings = []
    for (index, material), inherited, row in zip(roles, roles.values(), saved["roles"], strict=True):
        case = roots["cases"][index]
        alpha = Q(case["alpha"])
        joint = inherited["joint_reversal_ppm"]
        need((row["spring_index"], row["material_ppm"], row["joint_ppm"], Q(row["nominal_N_m_per_rad"]))
             == (index, material, joint, alpha * ei / span), "all registered fixed joint/material cases")

        def compare(proof, names, bounds, e, j):
            a, p, b, q = bounds
            sign, trials = proof["sign"], proof["trials"]
            need(type(sign) is int and sign in {-1, 0, 1} and len(trials) == 2 and
                 all(len(t["g"]) == steady["band_curvature_degree"] + 1 for t in trials),
                 "certificate orientation and trial degree")
            if sign == 0:
                need("lower_gap" not in proof, "unresolved comparison retains no sign claim")
                counts["unresolved_comparisons"] += 1
                return 0
            bending = 1 + Q(sign * e, ppm), 1 - Q(sign * e, ppm)
            springs = alpha * (1 + Q(sign * j, ppm)), alpha * (1 - Q(sign * j, ppm))
            if sign == -1:
                names, trials = names[::-1], trials[::-1]
            got = margin(models, trials, names, (a, b), (p, q), bending, springs,
                         case["stationary"], eta, scale, pi, counts)
            need(got == Q(proof["lower_gap"]) > 0, "independently integrated exact gap")
            counts["strict_certificates"] += 1
            return sign

        rects, cover_signs = [], Counter()
        for cell in row["outer_gap_cover"]:
            a, p, b, q = map(Q, cell["box"])
            need(common[0] <= a < b <= common[1] and speed[0] <= p < q <= speed[1],
                 "certified subrectangle inside original domain")
            rects.append(((a, b), (p, q)))
            cover_signs[compare(cell, outer, (a, p, b, q), material, joint)] += 1
        check_cover(rects, common, speed)
        counts["coverage_rectangles"] += len(rects)
        point = row["point"]
        c, r = Q(point["common"]), Q(point["rpm"])
        need(c == Q(inherited["reversal_witness"]["common"]) and r == plan["point_speed_rpm"],
             "registered common rigidity and point speed")
        box = c, r, c, r
        nominal = [compare(cert, names, box, 0, 0)
                   for cert, names in zip(point["nominal_adjacent"], adjacent, strict=True)]
        swaps = [compare(cert, names, box, material, joint)
                 for cert, names in zip(point["adverse_adjacent"], adjacent, strict=True)]
        lower, upper = check_point_search(point, box, material, joint, swaps, compare)
        excluded_everywhere = len(rects) == cover_signs[1]
        point_outer_order = point["outer_search"][0]["sign"] == 1
        findings.append({"spring_index": index, "material_ppm": material,
                         "forward_rectangles": cover_signs[1], "reversed_rectangles": cover_signs[-1],
                         "unresolved_rectangles": cover_signs[0], "full_reversal_excluded_on_domain": excluded_everywhere,
                         "exactly_three_strict_orders_at_point": point_outer_order and nominal == [1, 1] and swaps == [-1, -1],
                         "excluded_through_joint_ppm": lower, "attainable_at_joint_ppm": upper})
    return {"status": "PASS", "cases_audited": len(findings), "counts": dict(counts), "findings": findings}
