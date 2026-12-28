"""Bound the Hunter joint-mode discrepancy over independent speed windows."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRIOR = HERE.with_name("hunter-joint-mode-curvature-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-joint-mode-curvature-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PRIOR))
import run_joint_curvature as joint
from run_joint_curvature import claim, digest, encode, load, require
from linear import maximize_first


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    proof = load(RECEIPT)
    require(pin == digest(RECEIPT) and proof["status"] == proof["independent_audit"]["status"] == "PASS"
            and proof["exact_replay"], "pinned native-speed joint result")
    for path, digest_value in proof["files_sha256"].items():
        source = OWNER / path
        require(source.resolve() == source and source.is_relative_to(OWNER) and digest(source) == digest_value, "pinned Hunter source bytes")
    (_, groups, _), method = joint.bind()
    result = PRIOR / "results/study.json"
    prior = load(result)
    require(digest(result) == proof["study_sha256"] and prior["freeze_sha256"] == proof["freeze_sha256"]
            and load(PRIOR / "freeze.json") == method, "same exact native-speed optimum")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_speed_window.py", "audit_speed_window.py")}}
    return (plan, groups, prior), freeze


def chord_weights(x, left, right):
    weights = [(at-a)/(b-a) for at, a, b in product(x, left, right)]
    return min(weights), max(weights)


def ordinate_range(windows, observations, floor):
    bounds = {}
    for rpm, window in windows.items():
        lows, highs = [floor[rpm]], []
        if rpm in observations:
            lo, hi = observations[rpm]
            lows.append(lo)
            highs.append(hi)
        for a, b in combinations(sorted(observations), 2):
            if rpm in (a, b):
                continue
            weights = chord_weights(window, windows[a], windows[b])
            l, u = observations[a], observations[b]
            if a < rpm < b:
                lows.append(min(l[0]+x*(u[0]-l[0]) for x in weights))
            else:
                first, second = (l[1], u[0]) if rpm < a else (l[0], u[1])
                highs.append(max(first+x*(second-first) for x in weights))
        require(highs and max(lows) <= min(highs), "finite consistent interval for a latent ordinate")
        bounds[rpm] = max(lows), min(highs)
    return bounds


def compute_bounds(measured, delta, seed, windows):
    reading = {(rank, rpm): (seed*(f-delta)**2, (f+delta)**2) for rank, rpm, f in measured}
    first = ordinate_range(windows, {s: pair for (rank, s), pair in reading.items() if rank == 1}, {s: Q(0) for s in windows})
    trace_observed = {s: tuple(map(sum, zip(pair, first[s], strict=True))) for (rank, s), pair in reading.items() if rank == 2}
    trace = ordinate_range(windows, trace_observed, {s: 2*pair[0] for s, pair in first.items()})
    return first, trace


def relaxed(measured, delta, seed, width):
    speeds, rows = joint.constraints(measured, delta)
    rows = [row for row in rows if not row[0].startswith(("first_", "trace_"))]
    n = len(speeds)
    index = {s: i for i, s in enumerate(speeds, 1)}
    windows = {s: ((s-width)**2, (s+width)**2) for s in speeds}
    require(all(windows[a][1] < windows[b][0] for a, b in zip(speeds, speeds[1:])), "strictly ordered independent speed windows")
    bounds = compute_bounds(measured, delta, seed, windows)
    for a, b, c in combinations(speeds, 3):
        lo, hi = chord_weights(windows[b], windows[a], windows[c])
        for kind, by_rpm in zip(("first", "trace"), bounds, strict=True):
            diff_lo, diff_hi = by_rpm[c][0]-by_rpm[a][1], by_rpm[c][1]-by_rpm[a][0]
            candidates = []
            if diff_hi > 0:
                candidates.append(("lo", lo, (hi-lo)*max(0, -diff_lo)))
            if diff_lo < 0:
                candidates.append(("hi", hi, (hi-lo)*max(0, diff_hi)))
            if not candidates:
                candidates.append(("lo", lo, Q(0)))
            for label, weight, allowance in candidates:
                p = [Q(0)]*(1+2*n)
                for s, coefficient in zip((a, b, c), (1-weight, Q(-1), weight), strict=True):
                    p[index[s]] = coefficient
                    if kind == "trace":
                        p[n+index[s]] = coefficient
                rows.append((f"{kind}_{a}_{b}_{c}_{label}", p, allowance))
    optimum, dual, pivots = maximize_first(rows, 1+2*n)
    return {"q": str(optimum[0]), "dual_multipliers": {row[0]: str(v) for row, v in zip(rows, dual, strict=True) if v},
            "simplex_pivots": pivots, "inequalities": len(rows),
            "ordinate_intervals": [{str(s): list(map(str, pair)) for s, pair in boxes.items()} for boxes in bounds]}


def witness(measured, delta, width, reference):
    speeds = sorted({s for _, s, _ in measured})
    used = {s: Q(s) for s in speeds}
    best = reference
    probes = 0
    if Q(best["q"]) < 1:
        for _ in range(2):
            for speed in speeds:
                old = used[speed]
                trials = []
                for value in (speed-width, speed+width):
                    if value == old:
                        continue
                    used[speed] = value
                    card = joint.solve([(rank, used[s], f) for rank, s, f in measured], delta)
                    trials.append((Q(card["q"]), value, card))
                    probes += 1
                used[speed] = old
                q, value, card = max(trials, key=lambda x: (x[0], -x[1]))
                if q > Q(best["q"]):
                    used[speed], best = value, card
    rows = [[rpm, str(chosen), x, y] for rpm, (chosen, x, y) in zip(speeds, best["witness"], strict=True)]
    return {"q": best["q"], "readings": rows, "additional_speed_placements_checked": probes}


def evaluate(plan, groups, prior, marker):
    text = plan["frequency_halfwidth_Hz"]
    delta, width = map(Q, (text, plan["independent_speed_halfwidth_rpm"]))
    fits = []
    for pitch, measured in sorted(groups.items()):
        reference, = [r["joint"] for r in prior["fits"] if r["pitch_deg"] == pitch and r["frequency_halfwidth_Hz"] == text]
        seed = Q(reference["q"])
        feasible = witness(measured, delta, width, reference)
        enclosure = relaxed(measured, delta, seed, width) if Q(feasible["q"]) < 1 else {"q": "1", "normalization_limit": True}
        require(0 < seed <= Q(feasible["q"]) <= Q(enclosure["q"]) <= 1, "ordered feasible and relaxed bounds")
        fits.append({"pitch_deg": pitch, "observations": len(measured), "printed_speed_q": str(seed),
                     "attainable": feasible, "relaxation": enclosure})
    return marker | {"reading_windows": {"Hz": text, "rpm": plan["independent_speed_halfwidth_rpm"]}, "fits": fits}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh Hunter speed-window study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned speed-window method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(*inputs, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first speed-window outcome")
    if args.action == "replay":
        require(result.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical speed-window replay")
        print(args.study_sha256)
    else:
        from audit_speed_window import audit
        proof = audit(*inputs, load(result), marker)
        sys.stdout.buffer.write(encode(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
