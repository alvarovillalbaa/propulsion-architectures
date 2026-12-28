"""Reintegrate decisive spring trials and check the exact order or reversal."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise

from run_compliant import admit, bind, encode, need, recorded
from audit_root import local, pi_control


def bounds(row, beta, factor, speed_squared):
    p, mass, z, gram = row
    scaled = speed_squared / factor
    k = p + scaled * z
    upper = (factor * p + speed_squared * z) / mass
    gap = mass - beta * k
    residual = factor * gram[0] + speed_squared * gram[1] + speed_squared**2 / factor * gram[2]
    return upper, None if gap <= 0 else upper - residual / (mass**2 * gap)


def second_bound(cells, eta, trial, spring):
    p, b, _, _ = local(cells, eta, Q(trial["theta"]), list(map(Q, trial["g"])), spring)
    clamped = sum(m * (right**4 - left**4) / 12 for left, right, m, _ in cells)
    root = sum(m * (right**3 - left**3) / (3 * spring) for left, right, m, _ in cells)
    bound = min(clamped, clamped + root - b / p)
    need(bound > 0, "positive independently integrated second inverse bound")
    return bound


def audit(plan, geometry, models, steady, prior, saved, pin):
    need(saved["study"] == plan["study"] and saved["freeze_sha256"] == pin
         and saved["fraction_scale"] == plan["fraction_scale"], "exact study identity")
    length, rigidity, mu = (geometry[k] for k in ("span_m", "flap_rigidity_N_m2", "structural_line_density_kg_m"))
    eta, factor = geometry["root_m"] / length, rigidity / (mu * length**4)
    pi = list(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    pairs = tuple(pairwise(steady["profiles"]))
    lo_rpm, hi_rpm = map(Q, plan["speed_range_rpm"])
    counts = Counter()
    for old, case, token in zip(prior["cases"], saved["spring_cases"], plan["spring_alpha"], strict=True):
        alpha = Q(token)
        need(Q(case["alpha"]) == Q(old["alpha"]) == alpha
             and Q(case["root_stiffness_N_m_per_rad"]) == alpha * rigidity / length, "fixed spring in physical units")
        ordered, reversed_at = case["ordered_units"], case["strict_reversal_units"]
        steps = dict(case["search"])
        need(len(steps) == len(case["search"]) and steps[0] == "ordered"
             and all(type(n) is int and 0 <= n <= plan["max_tolerance_units"]
                     and s in ("ordered", "reversed", "unresolved") for n, s in steps.items())
             and ordered == max(n for n, s in steps.items() if s == "ordered")
             and reversed_at == min((n for n, s in steps.items() if s == "reversed"), default=None)
             and (reversed_at is None or ordered < reversed_at), "reported search endpoints")
        bands = [tuple(map(Q, b["rpm"])) for b in old["bands"] if not b["split"]]

        def verify_panel(record, pair, rpm, units, reverse):
            e = Q(units, plan["fraction_scale"])
            k_values = tuple((p * t / 30)**2 / factor for p, t in zip(pi, rpm, strict=True))
            roles = []
            for name, multiplier, trial in zip(pair, (1 + e, 1 - e), record["trials"], strict=True):
                cells = models[name]["cells"]
                spring = alpha / multiplier
                g = list(map(Q, trial["g"]))
                need(len(g) == steady["band_curvature_degree"] + 1, "complete curvature trial")
                data = local(cells, eta, Q(trial["theta"]), g, spring)
                beta = second_bound(cells, eta, old["stationary"][name]["trial"], spring)
                roles.append([bounds(data, beta, multiplier, k) for k in k_values])
                counts["decisive_trials_reintegrated"] += 1
            slow, fast = roles[::-1] if reverse else roles
            gaps = [lo - hi for (hi, _), (_, lo) in zip(slow, fast, strict=True) if lo is not None]
            name = "lower_reversed_gap" if reverse else "lower_ordered_gap"
            need(len(gaps) == len(k_values) and min(gaps) == Q(record[name]) > 0,
                 "independent exact compliant-rigidity order margin")

        cover = case["ordered_cover"]
        need(set(tuple(r["pair"]) for r in cover) == set(pairs), "complete adjacent comparisons")
        for pair in pairs:
            endpoint = lo_rpm
            for record in (r for r in cover if tuple(r["pair"]) == pair):
                a, b = map(Q, record["rpm"])
                depth = record["depth"]
                need(endpoint == a < b <= hi_rpm and 0 <= depth <= plan["maximum_bisection_depth"]
                     and any(l <= a < b <= r and (b - a) * 2**depth == r - l and (a - l) % (b - a) == 0
                             for l, r in bands), "contiguous complete certified speed bands")
                endpoint = b
                verify_panel(record, pair, (a, b), ordered, False)
                counts["ordered_bands_verified"] += 1
            need(endpoint == hi_rpm, "full common-speed endpoint")
        witness = case["reversal_witness"]
        if reversed_at is None:
            need(witness is None, "no unproved reversal claim")
        else:
            pair = tuple(witness["pair"])
            speed = Q(witness["rpm"])
            need(pair in pairs and lo_rpm <= speed <= hi_rpm, "admissible reversal speed and pair")
            verify_panel(witness, pair, (speed, speed), reversed_at, True)
            counts["strict_reversals_verified"] += 1
        counts["springs_checked"] += 1
    return {"status": "PASS", **counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *context, freeze = bind()
    saved = recorded(admit(freeze, args.freeze_sha256), args.study_sha256)
    print(encode(audit(*context, saved, args.freeze_sha256) | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
