"""Reintegrate continuous modal proofs and check the frequency conversion."""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise

from audit_domain import expected_query
from audit_joint import margin
from audit_shared import check_cover, local, pi_control, second_bound
from run_resolved import encode, initial_points, need, square_root


def mode_bounds(model, reference, trial, stiffness, flex, speed_squared, eta, counts):
    p, mass, g, residual = local(model["cells"], eta, Q(trial["theta"]), list(map(Q, trial["g"])), stiffness/flex)
    inverse = second_bound(model["cells"], eta, reference["trial"], stiffness/flex) / flex
    bounds = []
    for k in speed_squared:
        ritz = (flex*p+k*g)/mass
        denominator = mass**3*(1-inverse*ritz)
        numerator = sum(c*(k/flex)**i for i, c in enumerate(residual))
        low = max(Q(0), ritz-flex*numerator/denominator) if denominator > 0 else Q(0)
        bounds.append((low, ritz))
    counts["individual_mode_integrations"] += 1
    return min(a for a, _ in bounds), max(b for _, b in bounds)


def search_trace(plan, base, old, role, counts):
    roster = initial_points(plan, old, base["maximum_joint_scatter_ppm"])
    seeds = role["initial_upper_checks"]
    need(0 < len(seeds) <= len(roster) and [j for j, _ in seeds] == roster[:len(seeds)]
         and all(passed is False for _, passed in seeds[:-1])
         and (seeds[-1][1] is True or (seeds[-1][1] is False and len(seeds) == len(roster))),
         "registered initial point probes and first attaining endpoint")
    low, high = old["excluded_through_ppm"], seeds[-1][0] if seeds[-1][1] else None
    unsigned = set()
    accepted_low = accepted_high = None
    trace = role["queries"]
    for event in trace:
        j = event["joint_ppm"]
        need(high is not None and j == expected_query(low, high, unsigned, plan["target_bracket_ppm"])
             and 0 <= event["cells_visited"] <= plan["maximum_cells_per_query"]
             and 1 <= event["point_tests"] <= 5+event["cells_visited"], "registered search and bounded work")
        status = event["status"]
        if status == "excluded":
            low, accepted_low = j, event["proof_sha256"]
        elif status == "attainable":
            high, accepted_high = j, event["proof_sha256"]
        else:
            need(status == "undecided" and sha256(encode(event["detail"])).hexdigest() == event["proof_sha256"],
                 "preserved unsigned test")
            unsigned.add(j)
        counts[status+"_queries"] += 1
    need(len(trace) <= plan["maximum_queries_per_case"]
         and (high is None or len(trace) == plan["maximum_queries_per_case"]
              or expected_query(low, high, unsigned, plan["target_bracket_ppm"]) is None)
         and (low, high) == (role["excluded_through_ppm"], role["attainable_at_ppm"])
         and role["target_met"] == (high is not None and high-low <= plan["target_bracket_ppm"]),
         "reconstructed enclosure and search stopping rule")
    for pin, proof in ((accepted_low, role["lower_cover"]), (accepted_high, role["upper_witness"])):
        if pin is not None:
            need(pin == sha256(encode(proof)).hexdigest(), "final certificate matches the accepted query")
    counts["initial_point_trials"] += len(seeds)
    return low, high


def audit(plan, bound, roles, prior, saved, marker):
    base, (_, geometry, models, steady, roots), _ = bound
    common = tuple(map(Q, plan["common_rigidity_factor"]))
    rpm = tuple(map(Q, plan["speed_domain_rpm"]))
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    ei, length = geometry["flap_rigidity_N_m2"], geometry["span_m"]
    eta = geometry["root_m"]/length
    factor = ei/(geometry["structural_line_density_kg_m"]*length**4)
    grid = 1 << plan["square_root_fraction_bits"]
    conversion = square_root(factor, grid)
    error = Q(plan["reading_error_Hz"])
    profiles = steady["profiles"]
    outer = profiles[0], profiles[-1]
    need(saved["profiles"] == profiles == prior["profiles"] and all(saved[k] == v for k, v in marker.items()),
         "same preregistered frequency experiment")
    counts = Counter()
    for (index, material), old, row in zip(roles, prior["roles"], saved["roles"], strict=True):
        joint = roots["cases"][index]
        alpha = Q(joint["alpha"])
        ppm = base["fraction_scale"]
        need((row["spring_index"], row["material_ppm"], Q(row["nominal_N_m_per_rad"])) == (index, material, alpha*ei/length),
             "all inherited spring and material cases")
        low, high = search_trace(plan, base, old, row, counts)

        def verify(proof, pair, lot, speed, allowance, reversal):
            flex = 1+Q(material, ppm), 1-Q(material, ppm)
            spring = alpha*(1+Q(allowance, ppm)), alpha*(1-Q(allowance, ppm))
            trials = proof["trials"]
            need(len(trials) == 2 and all(len(t["g"]) == steady["band_curvature_degree"]+1 for t in trials),
                 "complete independent beam trial family")
            inputs = (pair, trials, flex, spring)
            names, vectors, bends, supports = (p[::-1] for p in inputs) if reversal else inputs
            gap = margin(models, vectors, names, lot, speed, bends, supports, joint["stationary"], eta, factor, pi, counts)
            need(gap == Q(proof["eigenvalue_gap_lower"]), "same continuous spectral margin")
            if gap >= 0 and not reversal:
                ratio = Q(0)
            else:
                k = [(p*speed[0]/30)**2/factor for p in pi]
                enclosures = [mode_bounds(models[name], joint["stationary"][name], trial, stiffness,
                                          lot[0]*rigid, k, eta, counts)
                              for name, trial, rigid, stiffness in zip(pair, trials, flex, spring, strict=True)]
                side = int(reversal)
                root_sum = sum(square_root(box[side], grid)[side] for box in enclosures)
                need(root_sum > 0, "positive independently integrated root sum")
                ratio = (gap if reversal else -gap)*conversion[1-side]/(2*pi[side]*root_sum)
            limit = (4 if pair == outer else 2)*error
            need(ratio == Q(proof["separation_Hz"]) and (ratio > limit if reversal else 0 <= ratio <= limit),
                 "same conservative nonoverlap bound in hertz")

        cover = []
        for cell in row["lower_cover"]:
            a, p, b, q = map(Q, cell["box"])
            need(common[0] <= a < b <= common[1] and rpm[0] <= p < q <= rpm[1], "valid exclusion box")
            verify(cell, outer, (a, b), (p, q), low, False)
            cover.append(((a, b), (p, q)))
        check_cover(cover, common, rpm)
        counts["lower_rectangles_verified"] += len(cover)

        control = row["strict_point_control"]
        if control is not None:
            c, n = map(Q, old["upper_witness"]["point"])
            verify(control, outer, (c, c), (n, n), old["attainable_at_ppm"], False)
            counts["strict_point_resolution_exclusions"] += 1
        upper = row["upper_witness"]
        if high is not None:
            c, n = map(Q, upper["point"])
            need(common[0] <= c <= common[1] and rpm[0] <= n <= rpm[1], "one admissible common witness setting")
            for pair, proof in zip((outer, *pairwise(profiles)), upper["comparisons"], strict=True):
                need(tuple(proof["pair"]) == pair and proof["joint_ppm"] == high, "same joint/material support for all gaps")
                verify(proof, pair, (c, c), (n, n), high, True)
                counts["attaining_gaps_verified"] += 1
            counts["attaining_settings_verified"] += 1
        else:
            need(upper is None, "preserved open upper endpoint")
    return {"status": "PASS", **counts}
