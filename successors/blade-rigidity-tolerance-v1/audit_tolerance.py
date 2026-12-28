"""Rebuild the decisive cover and reversal from the original mass profiles."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
import sys

from run_tolerance import HERE, OWNER, SPIN, bind, check_freeze, digest, encode, need, read

sys.path.insert(0, str(SPIN))
from audit import local_trial, pi_control
sys.path.pop(0)


def squared_bounds(row, alpha, speed, beta):
    """Direct quadratic-over-affine slope check before using the endpoints."""
    p, z, b, (u, v, w) = row
    a, c, d = alpha * alpha * u, alpha * v, w
    intercept = alpha * (b - beta * p)
    slope = -beta * z
    denominators = [intercept + slope * x for x in speed]
    need(min(denominators) > 0, "positive scaled Temple denominators")
    need(d * intercept**2 - c * slope * intercept + a * slope**2 >= 0,
         "nonnegative second derivative of scaled quadratic-over-affine defect")
    results = []
    for x, denom in zip(speed, denominators, strict=True):
        top = (alpha * p + x * z) / b
        lower = top - (a + c * x + d * x * x) / (b * b * denom)
        results.append((lower, top))
    return results


def verify(plan, parent, result, pin):
    beam = read(OWNER / parent["beam_fixture"])
    modal_source = read(OWNER / parent["parent_result"])
    section, = beam["segments"]
    stock, = beam["materials"]
    span = Q(section["r_outer_m"] - section["r_inner_m"])
    root = Q(section["r_inner_m"])
    # Area cancels in EI/(mu*L^4) for the rectangular section.
    factor = stock["youngs_modulus_Pa"] * section["thickness_m"]**2 / (12 * stock["density_kg_m3"] * span**4)
    need(Q(result["frequency_squared_factor_rad2_per_s2"]) == factor, "independent physical frequency factor")
    pi_low, pi_high = tuple(map(Q, parent["pi_enclosure"]))
    pi_control((pi_low, pi_high))
    profiles, beta = {}, {}
    for case in modal_source["cases"]:
        name = case["profile"]
        profile = [tuple(map(Q, row)) for row in case["relative_line_density_pieces"]]
        profiles[name] = profile
        beta[name] = sum(d * (b**4 - a**4) / 12 for a, b, d in profile) - Q(case["stationary"][-1]["ritz_lower"])
        need(beta[name] > 0, "positive bound on stationary second inverse eigenvalue")
    def margin(record, ppm, reverse=False):
        a, b = record["pair"]
        lo, hi = [Q(record["rpm"])] * 2 if reverse else list(map(Q, record["rpm"]))
        x = (lo * pi_low)**2 / (900 * factor), (hi * pi_high)**2 / (900 * factor)
        rows = [local_trial(profiles[name], root / span, list(map(Q, curve)))
                for name, curve in zip((a, b), record["curvatures"], strict=True)]
        d = Q(ppm, plan["fraction_scale"])
        stronger = squared_bounds(rows[0], 1 + d, x, beta[a] if reverse else Q(0))
        weaker = squared_bounds(rows[1], 1 - d, x, beta[b] if not reverse else Q(0))
        bounds = zip(stronger, weaker, strict=True)
        return min(s[0] - w[1] if reverse else w[0] - s[1] for s, w in bounds)

    need(result["study"] == plan["study"] and result["freeze_sha256"] == pin
         and result["fraction_scale"] == plan["fraction_scale"], "same study")
    need(result["speed_range_rpm"] == plan["speed_range_rpm"] and result["order"] == parent["profiles"], "same domain")
    lo, hi = result["tolerance_ppm"]
    need(0 <= lo < hi <= plan["witness_search_ceiling_ppm"], "nonempty reported bracket")
    probes = {r["ppm"]: r["status"] for r in result["search"]}
    need(probes[lo] == "ordered" and probes[hi] == "reversed", "registered endpoint outcomes")
    by_pair = {pair: [] for pair in pairwise(result["order"])}
    gaps = []
    for row in result["all_speed_lower_cover"]:
        score = margin(row, lo)
        need(score == Q(row["lower_ordered_gap"]) and score > 0, "exact positive continuous lower gap")
        gaps.append(score)
        by_pair[tuple(row["pair"])].append(tuple(map(Q, row["rpm"])))
    for bands in by_pair.values():
        intervals = sorted(bands)
        need(intervals and intervals[0][0] == plan["speed_range_rpm"][0]
             and intervals[-1][1] == plan["speed_range_rpm"][1]
             and all(a < b for a, b in intervals) and all(a[1] == b[0] for a, b in pairwise(intervals)),
             "full closed band coverage for the adjacent pair")
    test = result["upper_reversal_witness"]
    need(tuple(test["pair"]) in by_pair and plan["speed_range_rpm"][0] <= Q(test["rpm"]) <= plan["speed_range_rpm"][1],
         "reversal belongs to the same registered profiles and speeds")
    reversed_gap = margin(test, hi, reverse=True)
    need(reversed_gap == Q(test["lower_reversed_gap"]) and reversed_gap > 0, "strict positive reversed gap")
    return {"status": "PASS", "adjacent_pairs": len(by_pair), "certified_band_checks": len(gaps),
            "local_polynomial_trial_checks": 2 * (len(gaps) + 1),
            "tolerance_ppm": [lo, hi], "risk_witness_rpm": Q(test["rpm"]),
            "lower_bound_min_gap_Hz2": min(gaps) * factor / (4 * pi_high**2),
            "witness_reversed_gap_lower_Hz2": reversed_gap * factor / (4 * pi_high**2)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    check_freeze(plan, args.freeze_sha256)
    parent, _ = bind(plan)
    path = HERE / "results/study.json"
    report = verify(plan, parent, read(path), args.freeze_sha256)
    print(encode(report | {"study_sha256": digest(path)}).decode(), end="")
