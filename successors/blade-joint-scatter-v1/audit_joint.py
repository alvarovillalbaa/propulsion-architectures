"""Reintegrate all decisive modal forms and check continuous coverage."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from run_joint import admit, args, bind, encode, need, recorded
from audit_shared import check_cover, local, pi_control, second_bound


def margin(models, trials, names, lot, rpm, rigidity, springs, stationary, eta, scale, pi, counts):
    ref = lot[0] * rigidity[1]
    beta = second_bound(models[names[1]]["cells"], eta, stationary[names[1]]["trial"], springs[1] / ref) / ref
    speeds = tuple(dict.fromkeys((p*r/30)**2 / scale for p, r in zip(pi, rpm, strict=True)))
    gaps = []
    for shared in dict.fromkeys(lot):
        a, b = (shared * k for k in rigidity)
        p0, m0, g0, _ = local(models[names[0]]["cells"], eta, Q(trials[0]["theta"]), list(map(Q, trials[0]["g"])), springs[0] / a)
        p1, m1, g1, residual = local(models[names[1]]["cells"], eta, Q(trials[1]["theta"]), list(map(Q, trials[1]["g"])), springs[1] / b)
        counts["local_form_integrations"] += 2
        for k in speeds:
            high = (b * p1 + k * g1) / m1
            low = (a * p0 + k * g0) / m0
            denominator = 1 - beta * high
            need(denominator > 0, "positive Temple denominator at every certified vertex")
            r = sum(coefficient * (k / b)**i for i, coefficient in enumerate(residual))
            gaps.append(high - low - r * b**2 / (ref * m1**3 * denominator))
            counts["physical_parameter_corners"] += 1
    return min(gaps)


def audit(bound, marker, saved):
    plan, (_, geometry, models, steady, root), previous = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    length = geometry["span_m"]
    EI = geometry["flap_rigidity_N_m2"]
    eta = geometry["root_m"] / length
    eig_scale = EI / (geometry["structural_line_density_kg_m"] * length**4)
    lot = tuple(map(Q, plan["common_rigidity_factor"]))
    rpm = tuple(map(Q, plan["speed_range_rpm"]))
    fraction = plan["fraction_scale"]
    pair_order = tuple(zip(steady["profiles"], steady["profiles"][1:]))
    counts = Counter()
    need(all(saved[k] == v for k, v in marker.items()) and saved["fraction_scale"] == fraction, "same frozen identity")
    for row, root_case, prior in zip(saved["springs"], root["cases"], previous["rows"], strict=True):
        alpha = Q(root_case["alpha"])
        need(Q(row["alpha"]) == alpha and Q(row["nominal_root_stiffness_N_m_per_rad"]) == alpha * EI / length
             and row["prior_material_only_order_ppm"] == prior["ordered_units"], "matched nominal joint and parent control")
        for entry, material in zip(row["rows"], plan["differential_rigidity_ppm"], strict=True):
            need(material == entry["rigidity_ppm"] <= prior["ordered_units"], "declared rigidity support")
            e = Q(material, fraction)
            lower, upper = (entry[k] for k in ("joint_ordered_ppm", "joint_reversal_ppm"))
            need(lower is not None and 0 <= lower <= plan["maximum_joint_scatter_ppm"]
                 and (upper is None or lower < upper <= plan["maximum_joint_scatter_ppm"]), "valid preserved bracket")
            search = entry["search"]
            need(all(type(k) is int and 0 <= k <= plan["maximum_joint_scatter_ppm"] and s in {
                "ordered", "stationary_reversal", "no_stationary_witness", "reversed", "unresolved"} for k, s in search)
                and [k for k, s in search if s == "ordered"] == [lower]
                and min((k for k, s in search if s in {"stationary_reversal", "reversed"}), default=None) == upper
                and [k for k, s in search if s == "unresolved"] == [x["units"] for x in entry["unresolved"]],
                "retained search distinguishes unknown from signs")

            def verify(proof, box_lot, box_rpm, units, reversed_order):
                names, trials = tuple(proof["pair"]), proof["trials"]
                need(names in pair_order and len(trials) == 2 and all(len(t["g"]) == steady["band_curvature_degree"] + 1 for t in trials),
                     "same profiles and trial degree")
                q = Q(units, fraction)
                direction = -1 if reversed_order else 1
                if reversed_order:
                    names, trials = names[::-1], trials[::-1]
                r = 1 + direction * e, 1 - direction * e
                springs = alpha + direction * alpha * q, alpha - direction * alpha * q
                got = margin(models, trials, names, box_lot, box_rpm, r, springs, root_case["stationary"], eta, eig_scale, pi, counts)
                need(got == Q(proof["lower_gap"]) > 0, "independent exact local-coordinate spectral gap")

            regions = defaultdict(list)
            for proof in entry["ordered_cover"]:
                bounds = tuple(map(Q, proof["common"])), tuple(map(Q, proof["rpm"]))
                need(all(domain[0] <= interval[0] < interval[1] <= domain[1] for domain, interval in zip((lot, rpm), bounds, strict=True)),
                     "each closed proof rectangle stays in the registered domain")
                verify(proof, *bounds, lower, False)
                regions[tuple(proof["pair"])].append(bounds)
                counts["rectangles_verified"] += 1
            need(set(regions) == set(pair_order), "both adjacent modal orderings fully represented")
            for boxes in regions.values():
                check_cover(boxes, lot, rpm)
            proof = entry["reversal_witness"]
            if upper is None:
                need(proof is None, "absent strict reversal remains explicit")
            else:
                common, speed = Q(proof["common"]), Q(proof["rpm"])
                need(lot[0] <= common <= lot[1] and rpm[0] <= speed <= rpm[1], "reversal inside the tested domain")
                verify(proof, (common, common), (speed, speed), upper, True)
                counts["reversals_verified"] += 1
            counts["material_and_joint_comparisons"] += 1
        counts["springs_checked"] += 1
    need(counts["springs_checked"] == 5 and counts["material_and_joint_comparisons"] == 15, "full registered denominator")
    return {"status": "PASS", **counts}


if __name__ == "__main__":
    options = args()
    bound, freeze = bind()
    marker = admit(freeze, options.freeze_sha256)
    report = audit(bound, marker, recorded(marker, options.study_sha256))
    print(encode(report | {"freeze_sha256": options.freeze_sha256, "study_sha256": options.study_sha256}).decode(), end="")
