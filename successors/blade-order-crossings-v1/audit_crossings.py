"""Check the crossing certificates by tip-oriented exact integration."""

from collections import Counter
from fractions import Fraction as Q
from itertools import groupby

from audit_joint import margin
from audit_shared import local, pi_control, second_bound
from run_joint import need


def spectral_interval(cells, eta, trial, stationary, rigidity, spring, speed_bounds):
    effective = spring / rigidity
    elastic, mass, geometric, gram = local(cells, eta, Q(trial["theta"]), list(map(Q, trial["g"])), effective)
    beta = second_bound(cells, eta, stationary, effective) / rigidity
    upper = []
    lower = []
    for speed in speed_bounds:
        ritz = (rigidity * elastic + speed * geometric) / mass
        residual = sum(coefficient * (speed / rigidity)**i for i, coefficient in enumerate(gram))
        need(1 - beta * ritz > 0 and residual >= 0, "valid independent point bound")
        upper.append(ritz)
        lower.append(ritz - residual * rigidity / (mass**3 * (1 - beta * ritz)))
    return min(lower), max(upper)


def concavity_bounds(samples):
    (p, d0), (a, d1), (b, d2), (q, d3) = samples
    width_left, width_right = (a - p) * (a + p), (q - b) * (q + b)
    bounds = []
    for i in range(2):
        bounds.append(((d3[i][0] - d2[i][1]) / width_right,
                       (d1[i][1] - d0[i][0]) / width_left))
    return bounds[1][0] - bounds[0][1], bounds[1][1] - bounds[0][0]


def audit(plan, bound, roles, result, marker):
    old, (_, geometry, models, steady, roots), _ = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    length = geometry["span_m"]
    eta = geometry["root_m"] / length
    EI = geometry["flap_rigidity_N_m2"]
    scale = EI / (geometry["structural_line_density_kg_m"] * length**4)
    factor = old["fraction_scale"]
    domain = tuple(map(Q, plan["speed_domain_rpm"]))
    profiles = steady["profiles"]
    adjacent = tuple(zip(profiles, profiles[1:]))
    counts = Counter()
    need(all(result[k] == v for k, v in marker.items())
         and result["parent_study_sha256"] == plan["parent_study_sha256"], "parent and freeze identity")
    expected = [(i, e, pair) for i, e in roles for pair in adjacent]
    need(len(result["paths"]) == len(expected), "complete path count")
    for path, (i, e, pair) in zip(result["paths"], expected, strict=True):
        parent = roles[i, e]
        witness = parent["reversal_witness"]
        nominal, stationary = Q(roots["cases"][i]["alpha"]), roots["cases"][i]["stationary"]
        common, j = Q(witness["common"]), parent["joint_reversal_ppm"]
        need((path["spring_index"], path["material_ppm"], tuple(path["pair"]), path["joint_ppm"], Q(path["common"]))
             == (i, e, pair, j, common) and Q(path["nominal_N_m_per_rad"]) == nominal * EI / length
             and path["witness_pair"] == witness["pair"] and path["witness_rpm"] == witness["rpm"], "fixed parent corner")
        material = 1 + Q(e, factor), 1 - Q(e, factor)
        springs = nominal * (1 + Q(j, factor)), nominal * (1 - Q(j, factor))

        def check_trials(trials):
            need(len(trials) == 2 and all(len(t["g"]) == steady["band_curvature_degree"] + 1 for t in trials),
                 "same polynomial trial domain")

        cells = path["segments"]
        end = domain[0]
        for cell in cells:
            lo, hi = map(Q, cell["rpm"])
            sign = cell["sign"]
            trials = cell["trials"]
            check_trials(trials)
            need(lo == end and lo < hi <= domain[1] and sign in {0, 1, -1}, "exact ordered speed partition")
            end = hi
            if sign == 0:
                need(hi - lo <= plan["terminal_width_rpm"], "retained terminal-width cell")
                counts["terminal_cells"] += 1
                continue
            inputs = (trials, pair, material, springs)
            if sign == -1:
                inputs = tuple(x[::-1] for x in inputs)
            oriented_trials, names, rigidity, spring = inputs
            gap = margin(models, oriented_trials, names, (common, common), (lo, hi), rigidity,
                         spring, stationary, eta, scale, pi, counts)
            need(gap == Q(cell["lower_gap"]) > 0, "independently checked continuous gap sign")
            counts["signed_cells"] += 1
        need(end == domain[1], "full speed coverage")
        if list(pair) == witness["pair"]:
            rpm = Q(witness["rpm"])
            need(any(Q(c["rpm"][0]) <= rpm <= Q(c["rpm"][1]) and c["sign"] == -1 for c in cells),
                 "new continuous cover recovers the parent reversal")
            counts["parent_reversals_recovered"] += 1

        blocks = [(sign, list(group)) for sign, group in groupby(cells, key=lambda cell: cell["sign"])]
        unknown = [k for k, (sign, _) in enumerate(blocks) if sign == 0]
        need(len(unknown) == len(path["crossing_groups"]), "every unsigned component accounted for")
        for k, group in zip(unknown, path["crossing_groups"], strict=True):
            joined = blocks[k][1]
            lo, hi = Q(joined[0]["rpm"][0]), Q(joined[-1]["rpm"][1])
            signs = [blocks[k - 1][0] if k else 0, blocks[k + 1][0] if k + 1 < len(blocks) else 0]
            need(list(map(Q, group["rpm"])) == [lo, hi] and group["endpoint_signs"] == signs, "maximal unsigned component")
            expected_class = "at_least_one" if signs[0] * signs[1] == -1 else "undecided"
            attempts = group["attempts"]
            offsets = plan["slope_offsets_rpm"] if expected_class == "at_least_one" else []
            need(len(attempts) <= len(offsets), "registered secant budget")
            for offset, attempt in zip(offsets, attempts):
                need(expected_class != "unique" and attempt["offset_rpm"] == offset, "secant attempt sequence")
                points = (max(domain[0], lo - offset), lo, hi, min(domain[1], hi + offset))
                need(points[0] < lo < hi < points[-1] and len(attempt["points"]) == 4, "valid secant geometry")
                samples = []
                for rpm, record in zip(points, attempt["points"], strict=True):
                    trials = record["trials"]
                    check_trials(trials)
                    need(Q(record["rpm"]) == rpm, "registered spectral speed")
                    v = tuple((p * rpm / 30)**2 / scale for p in pi)
                    eigenvalues = [spectral_interval(models[name]["cells"], eta, trial, stationary[name]["trial"],
                                                     common * bending, spring, v)
                                   for name, trial, bending, spring in zip(pair, trials, material, springs, strict=True)]
                    need(eigenvalues == [tuple(map(Q, x)) for x in record["eigenvalues"]], "independent point enclosures")
                    counts["secant_spectral_points"] += 1
                    samples.append((rpm, eigenvalues))
                low, high = concavity_bounds(samples)
                need(low <= high and [low, high] == list(map(Q, attempt["gap_slope"])), "independent gap secant arithmetic")
                if (signs == [1, -1] and high < 0) or (signs == [-1, 1] and low > 0):
                    expected_class = "unique"
            need(expected_class == group["classification"] and (expected_class == "unique" or len(attempts) == len(offsets)),
                 "independent crossing classification")
            counts[expected_class] += 1
        counts["paths_verified"] += 1
    return {"status": "PASS", **counts}
