"""Verify modal samples and continuous adverse speed margins independently."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product

from audit_resolved import mode_bounds
from audit_shared import pi_control
from run_mismatch import need, square_root


def verify_cell(point, i, a, b, d, cap, pad, domain, l, u):
    a2, b2 = a*a, b*b
    fa, fb = point(i, a), point(i, b)

    def adverse(n):
        return point(i+1, min(n+d, cap))

    ga, gb = adverse(a), adverse(b)
    maximum = min(l*fa[1]-u*ga[0], l*fb[1]-u*gb[0])
    if b == a or a+d >= cap:
        return l*fa[0]-u*ga[1], maximum
    left, right = max(domain[0], a-pad), min(domain[1], b+pad)
    lines = []
    high_slope = (fb[0]-fa[0])/(b2-a2)
    if left < a:
        gain = max(0, (ga[1]-adverse(left)[0])/(a2-left**2))
        lines.append((l*fa[0]-u*ga[1], l*high_slope-u*gain))
    if b < right:
        gain = max(0, (adverse(right)[0]-gb[1])/(right**2-b2))
        lines.append((l*fa[0]-u*gb[1]+u*gain*(b2-a2), l*high_slope-u*gain))
    need(lines, "outside support for the concavity bound")
    locations = [Q(0), b2-a2]
    if len(lines) == 2:
        (v0, m0), (v1, m1) = lines
        if m0 != m1:
            p = (v1-v0)/(m0-m1)
            if 0 < p < b2-a2:
                locations.append(p)
    minimum = min(max(v+m*x for v, m in lines) for x in locations)
    return minimum, maximum


def audit(plan, settings, bound, roles, previous, inherited, result, mark):
    base, (_, geometry, models, steady, roots), _ = bound
    names = steady["profiles"]
    need(all(result[k] == v for k, v in mark.items())
         and result["profiles"] == names == previous["profiles"] == inherited["profiles"],
         "same physical comparison and case order")
    eta = geometry["root_m"]/geometry["span_m"]
    factor = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    grid = 1 << settings["square_root_fraction_bits"]
    scale = square_root(factor, grid)
    ppm, gamma = base["fraction_scale"], Q(settings["gain_error_fraction"])
    domain = tuple(map(Q, settings["speed_domain_rpm"]))
    resolution = Q(plan["halfwidth_resolution_Hz"])
    counts = Counter()
    roster = list(product(plan["absolute_width_millirpm"], plan["maximum_pair_separation_millirpm"]))
    for (index, material), old, prior, row in zip(roles, previous["roles"], inherited["roles"], result["roles"], strict=True):
        root = roots["cases"][index]
        alpha = Q(root["alpha"])
        need((row["spring_index"], row["material_ppm"]) == (index, material)
             and set(row["arms"]) == set(settings["gain_modes"]), "complete inherited elastic cases")
        for mode, value in row["arms"].items():
            earlier = old["arms"][mode]
            lot, nominal = map(Q, earlier["upper_witness"]["point"])
            allowance = Q(earlier["attainable_at_ppm"], ppm)
            low_gain, high_gain = 1-gamma, 1-gamma if mode == "shared" else 1+gamma
            s, t = map(Q, prior["arms"][mode][0]["witness"]["middle"])
            need(list(map(Q, value["middle"])) == [s, t] and Q(value["nominal_speed_rpm"]) == nominal,
                 "same fixed matched-speed triple")
            points = {}
            for key, record in value["points"].items():
                i0, speed = key.split(":")
                i, rpm = int(i0), Q(speed)
                need(0 <= i < len(names) and domain[0] <= rpm <= domain[1], "modal sample in inherited domain")
                x, y = ((Q(1), Q(1)), (s, t), (Q(0), Q(0)))[i]
                trial = record["trial"]
                need(len(trial["g"]) == steady["band_curvature_degree"]+1, "same continuous trial degree")
                rigidity = lot*(1+Q(material, ppm)*(2*x-1))
                stiffness = alpha*(1+allowance*(2*y-1))
                k = tuple((rpm*p/30)**2/factor for p in pi)
                first, second = mode_bounds(models[names[i]], root["stationary"][names[i]], trial, stiffness,
                                            rigidity, k, eta, counts)
                f = square_root(first, grid)[0]*scale[0]/(2*pi[1]), square_root(second, grid)[1]*scale[1]/(2*pi[0])
                need(tuple(map(Q, record["Hz"])) == f and f[0] <= f[1], "literal modal enclosures")
                points[i, rpm] = f
            for (w, d0), probe in zip(roster, value["probes"], strict=True):
                a, b = max(domain[0], nominal-Q(w, 1000)), min(domain[1], nominal+Q(w, 1000))
                d = Q(d0, 1000)
                need(probe["absolute_width_millirpm"] == w and probe["maximum_pair_separation_millirpm"] == d0
                     and list(map(Q, probe["band_rpm"])) == [a, b], "same coupled shaft speed domain")
                margins = []
                for i, gap in zip((0, 1), probe["gaps"], strict=True):
                    cursor = a
                    parts = []
                    cover = gap["cover"]
                    need(1 <= len(cover) <= plan["maximum_splits_per_gap"]+2, "bounded complete cover")
                    for data in cover:
                        x, y, low, high = map(Q, data)
                        need(x == cursor and a <= x <= y <= b and (y > x or a == b), "contiguous speed cover")
                        actual = verify_cell(lambda mode, rpm: points[mode, rpm], i, x, y, d, b,
                                             plan["secant_pad_rpm"], domain, low_gain, high_gain)
                        need(actual == (low, high) and low <= high, "literal concavity and point bound")
                        cursor = y
                        parts.append(actual)
                    margin = tuple(map(min, zip(*parts, strict=True)))
                    need(cursor == b and margin == tuple(map(Q, gap["minimum_gap_Hz"])), "full adjacent margin enclosure")
                    margins.append(margin)
                    counts["continuous_cells_checked"] += len(parts)
                l, u = (min(z)/2 for z in zip(*margins, strict=True))
                status = "attainable" if l > 0 else "excluded" if u <= 0 else "unresolved"
                need(l <= u and [l, u] == list(map(Q, probe["error_halfwidth_Hz"]))
                     and probe["strict_status"] == status and probe["resolution_met"] == (u-l <= resolution),
                     "same signed interval for simultaneous strict order")
                counts["probes_checked"] += 1
                counts["resolution_met"] += probe["resolution_met"]
    return {"status": "PASS", **counts}
