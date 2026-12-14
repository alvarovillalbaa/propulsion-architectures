"""Reintegrate final threshold certificates and reconstruct search accounting."""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise

from audit_joint import margin
from audit_shared import check_cover, pi_control
from run_joint import encode, need


def expected_query(low, high, unsigned, tolerance):
    if high-low > tolerance:
        edges = sorted({low, high} | {j for j in unsigned if low < j < high})
        widths = [(b-a, a, b) for a, b in pairwise(edges)]
        largest = max(w for w, _, _ in widths)
        if largest > 1:
            return next((a+b)//2 for w, a, b in widths if w == largest)
    return None


def verify_trace(plan, row, inherited, counts):
    low, high = inherited["joint_ppm"], inherited["point"]["attainable_at_joint_ppm"]
    need(row["initial_ppm"] == [low, high], "pinned initial search bracket")
    unsigned, accepted_low, accepted_high = set(), None, None
    queries = row["queries"]
    for step in queries:
        j = expected_query(low, high, unsigned, plan["target_bracket_ppm"])
        need(j is not None and type(step["joint_ppm"]) is int and step["joint_ppm"] == j
             and 0 <= step["cells_visited"] <= plan["maximum_cells_per_query"]
             and 1 <= step["point_tests"] <= 5+step["cells_visited"]
             and len(step["certificate_sha256"]) == 64, "registered untried midpoint and bounded search work")
        if step["status"] == "excluded":
            need(1 <= step["cells_certified"] <= step["cells_visited"], "complete positive proof reported")
            low, accepted_low = j, step
        elif step["status"] == "attainable":
            high, accepted_high = j, step
        else:
            need(step["status"] == "undecided" and step["detail"]["reason"] in ("tile_depth", "query_cell_budget")
                 and sha256(encode(step["detail"])).hexdigest() == step["certificate_sha256"],
                 "retained indeterminate query and reason")
            unsigned.add(j)
        counts[step["status"]+"_queries"] += 1
        counts["cells_visited"] += step["cells_visited"]
        counts["point_tests"] += step["point_tests"]
    need(len(queries) <= plan["maximum_queries_per_case"]
         and (len(queries) == plan["maximum_queries_per_case"] or expected_query(low, high, unsigned, plan["target_bracket_ppm"]) is None)
         and (row["excluded_through_ppm"], row["attainable_at_ppm"]) == (low, high)
         and row["target_met"] == (high-low <= plan["target_bracket_ppm"]), "final bracket and stopping rule")
    for event, proof in ((accepted_low, row["lower_cover"]), (accepted_high, row["upper_witness"])):
        if event is not None:
            need(sha256(encode(proof)).hexdigest() == event["certificate_sha256"], "accepted proof matches query record")
    if accepted_low is not None:
        need(len(row["lower_cover"]) == accepted_low["cells_certified"], "accepted rectangle count")
    if accepted_high is not None:
        need(row["upper_witness"]["point"] == accepted_high["point"], "accepted attaining point")
    return low, high


def audit(plan, bound, roles, old, marker, saved):
    prior, (_, geometry, models, steady, roots), _ = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    span = geometry["span_m"]
    ei = geometry["flap_rigidity_N_m2"]
    eta = geometry["root_m"]/span
    scale = ei/(geometry["structural_line_density_kg_m"]*span**4)
    ppm = prior["fraction_scale"]
    common = tuple(map(Q, plan["common_rigidity_factor"]))
    speed = tuple(map(Q, plan["speed_domain_rpm"]))
    profiles = steady["profiles"]
    outer = profiles[0], profiles[-1]
    counts = Counter()
    need(all(saved[k] == v for k, v in marker.items()) and saved["profiles"] == profiles == old["profiles"],
         "same frozen identity and profile support")
    checked = []
    for (index, material), inherited, row in zip(roles, old["roles"], saved["roles"], strict=True):
        case = roots["cases"][index]
        alpha = Q(case["alpha"])
        need((row["spring_index"], row["material_ppm"], Q(row["nominal_N_m_per_rad"])) == (index, material, alpha*ei/span),
             "all registered fixed spring/material regimes")
        low, high = verify_trace(plan, row, inherited, counts)

        def verify(proof, pair, rb, sb, j, reverse):
            sign = -1 if reverse else 1
            bending = 1+Q(sign*material, ppm), 1-Q(sign*material, ppm)
            springs = alpha*(1+Q(sign*j, ppm)), alpha*(1-Q(sign*j, ppm))
            trials = proof["trials"]
            need(len(trials) == 2 and all(len(t["g"]) == steady["band_curvature_degree"]+1 for t in trials),
                 "correct complete trial family")
            if reverse:
                pair, trials = pair[::-1], trials[::-1]
            got = margin(models, trials, pair, rb, sb, bending, springs, case["stationary"], eta, scale, pi, counts)
            need(got == Q(proof["lower_gap"]) > 0, "positive independently integrated spectral margin")

        rects = []
        for cell in row["lower_cover"]:
            a, p, b, q = map(Q, cell["box"])
            need(common[0] <= a < b <= common[1] and speed[0] <= p < q <= speed[1], "complete tiling bounds")
            verify(cell, outer, (a, b), (p, q), low, False)
            rects.append(((a, b), (p, q)))
        check_cover(rects, common, speed)
        counts["final_cover_rectangles"] += len(rects)
        point = row["upper_witness"]
        a, n = map(Q, point["point"])
        need(common[0] <= a <= common[1] and speed[0] <= n <= speed[1], "attaining point in the full common domain")
        for comparison, pair in zip(point["comparisons"], (outer, *pairwise(profiles)), strict=True):
            j = comparison["joint_ppm"]
            need(comparison["pair"] == list(pair) and low > 0 and 0 <= j <= high and (pair != outer or j == high),
                 "same pair and comparison support contained in upper allowance")
            verify(comparison, pair, (a, a), (n, n), j, True)
            counts["simultaneous_inequalities"] += 1
        checked.append({"spring_index": index, "material_ppm": material, "excluded_through_ppm": low,
                        "attainable_at_ppm": high, "upper_point": [a, n], "target_met": row["target_met"]})
    return {"status": "PASS", "cases": checked, "counts": dict(counts)}
