"""Verify native frequency bounds, ordered shapes and an exact dual optimum."""

from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import product

from run_joint_curvature import SOURCE, require, solve


def shape_and_dual(measured, delta, card, counts):
    q = Q(card["q"])
    speeds = sorted({rpm for _, rpm, _ in measured})
    witness = {rpm: tuple(map(Q, (first, second))) for rpm, first, second in card["witness"]}
    require(list(witness) == speeds and len(card["witness"]) == len(speeds) and 0 < q <= 1,
            "ordered unique native readings and latent knots")
    rows = {"q_limit": ({"q": Q(1)}, Q(1))}
    for speed, (low, high) in witness.items():
        require(0 <= low <= high, "ordered nonnegative squared modes")
        rows[f"order_{speed}"] = ({(1, speed): Q(1), (2, speed): Q(-1)}, Q(0))
    for a, b, c in zip(speeds, speeds[1:], speeds[2:]):
        xa, xb, xc = (rpm*rpm for rpm in (a, b, c))
        for label, ranks in (("first", (1,)), ("trace", (1, 2))):
            x, y, z = [sum(witness[s][j-1] for j in ranks) for s in (a, b, c)]
            require((y-x)/(xb-xa) >= (z-y)/(xc-xb), "literal concavity of mode or sum")
            factors = dict(zip((a, b, c), (xc-xb, xa-xc, xb-xa), strict=True))
            rows[f"{label}_{b}"] = ({(rank, speed): weight for rank, (speed, weight) in product(ranks, factors.items())}, Q(0))
            counts["secant_checks"] += 1
    for rank, rpm, frequency in measured:
        first, second = (frequency-delta)**2, (frequency+delta)**2
        require(q*first <= witness[rpm][rank-1] <= second, "literal normalized reading bounds")
        rows[f"lower_{rank}_{rpm}"] = ({"q": first, (rank, rpm): Q(-1)}, Q(0))
        rows[f"upper_{rank}_{rpm}"] = ({(rank, rpm): Q(1)}, second)
        counts["reading_checks"] += 1

    price = {k: Q(v) for k, v in card["dual_multipliers"].items()}
    require(price.keys() <= rows.keys() and all(v > 0 for v in price.values()), "included dual rows have positive multipliers")
    coefficients, optimum = Counter(), Q(0)
    for label, weight in price.items():
        entries, bound = rows[label]
        optimum += weight*bound
        for variable, number in entries.items():
            coefficients[variable] += weight*number
    require(coefficients["q"] >= 1 and all(v >= 0 for k, v in coefficients.items() if k != "q") and optimum == q,
            "independent nonnegative linear combination proves optimal q")
    counts["dual_certificates_checked"] += 1
    counts["dual_terms_checked"] += len(price)


def audit(plan, groups, observed, saved, marker):
    require(all(saved[k] == v for k, v in marker.items()), "same pinned result")
    groups_literal = {pitch: [] for pitch in groups}
    with (SOURCE / "observations.csv").open(newline="") as stream:
        header, *rows = csv.reader(stream, strict=True)
        require(header == ["pitch_deg", "mode", "rpm", "observed_Hz", "hunter_Hz"], "literal Hunter archive columns")
        for pitch, mode, speed, observed_hz, calculated in rows:
            if observed_hz:
                groups_literal[int(pitch)].append((int(mode), int(speed), Q(observed_hz)))
    require(groups == groups_literal and sum(map(len, groups_literal.values())) == saved["measured_rows"] == 23,
            "all measured rows and only measured rows enter the joint fit")
    baseline = {(r["pitch_deg"], r["frequency_halfwidth_Hz"]): r["normalized_ratio_squared"]
                for r in observed["reading_window_comparisons"] if Q(r["speed_halfwidth_rpm"]) == 0}
    counts = Counter()
    for (pitch, text), row in zip(product(sorted(groups_literal), plan["frequency_halfwidths_Hz"]), saved["fits"], strict=True):
        measured = groups_literal[pitch]
        require((pitch, text, len(measured)) == (row["pitch_deg"], row["frequency_halfwidth_Hz"], row["observations"])
                and row["first_mode_q"] == baseline[pitch, text] and Q(row["joint"]["q"]) <= Q(row["first_mode_q"]),
                "paired comparison to the archived fundamental-only bound")
        shape_and_dual(measured, Q(text), row["joint"], counts)

    for low, high, answer in (([1, 2, 2], [2, 2, 3], Q(1)), ([1, 1, 1], [2, 2, 3], Q(8, 11))):
        measured = [(rank, rpm, Q(f)) for rank, freqs in enumerate((low, high), 1) for rpm, f in enumerate(freqs, 1)]
        result = solve(measured, Q(0))
        require(Q(result["q"]) == answer, "hand-computed crossing and convex-trace controls")
        shape_and_dual(measured, Q(0), result, Counter())
        counts["exact_toy_controls"] += 1
    return {"status": "PASS", "counts": counts}
