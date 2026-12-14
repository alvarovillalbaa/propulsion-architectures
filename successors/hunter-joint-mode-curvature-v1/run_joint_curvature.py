"""Certify joint low-mode curvature on the native asynchronous Hunter rows."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
import sys

from linear import maximize_first

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRIOR = HERE.with_name("hunter-first-mode-curvature-v1")
SOURCE = HERE.with_name("hunter-twisted-blade-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hunter-first-mode-curvature-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(SOURCE))
from run import claim, digest, encode, load, records, require


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    proof = load(RECEIPT)
    require(pin == digest(RECEIPT) and proof["status"] == proof["independent_audit"]["status"] == "PASS"
            and proof["byte_identical_replay"], "pinned first-mode curvature evidence")
    for path, digest_value in proof["files_sha256"].items():
        source = OWNER / path
        require(source.resolve() == source and source.is_relative_to(OWNER) and digest(source) == digest_value, "pinned Hunter source bytes")
    reference = PRIOR / "results/study.json"
    observed = load(reference)
    require(digest(reference) == proof["study_sha256"] and observed["freeze_sha256"] == proof["freeze_sha256"], "same first-mode result")
    groups = defaultdict(list)
    for row in records("observations.csv"):
        if row["observed_Hz"]:
            groups[int(row["pitch_deg"])].append((int(row["mode"]), int(row["rpm"]), Q(row["observed_Hz"])))
    require(sum(map(len, groups.values())) == 23 and set(groups) == {0, 20, 40}, "complete measured two-mode roster")
    method = {"study": plan["study"], "parent_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in ("README.md", "protocol.json", "linear.py", "run_joint_curvature.py", "audit_joint_curvature.py")}}
    return (plan, groups, observed), method


def constraints(measured, delta):
    speeds = sorted({rpm for _, rpm, _ in measured})
    squared = [s*s for s in speeds]
    n = len(speeds)
    variables = 1+2*n
    rows = []

    def add(label, terms, bound=0):
        a = [0]*variables
        for i, weight in terms:
            a[i] += weight
        rows.append((label, a, bound))

    add("q_limit", [(0, 1)], 1)
    for k, s in enumerate(speeds, 1):
        add(f"order_{s}", [(k, 1), (n+k, -1)])
    for k in range(1, n-1):
        left, right = squared[k]-squared[k-1], squared[k+1]-squared[k]
        first = [(k, right), (k+1, -left-right), (k+2, left)]
        add(f"first_{speeds[k]}", first)
        add(f"trace_{speeds[k]}", first+[(n+j, w) for j, w in first])
    for rank, speed, f in sorted(measured):
        i = 1+(rank-1)*n+speeds.index(speed)
        add(f"lower_{rank}_{speed}", [(0, (f-delta)**2), (i, -1)])
        add(f"upper_{rank}_{speed}", [(i, 1)], (f+delta)**2)
    return speeds, rows


def solve(measured, delta):
    speeds, rows = constraints(measured, delta)
    n = len(speeds)
    x, dual, pivots = maximize_first(rows, 1+2*n)
    return {"q": str(x[0]), "witness": [[speed, str(x[i]), str(x[n+i])] for i, speed in enumerate(speeds, 1)],
            "dual_multipliers": {row[0]: str(v) for row, v in zip(rows, dual, strict=True) if v}, "simplex_pivots": pivots}


def evaluate(plan, groups, observed, marker):
    first = {(r["pitch_deg"], r["frequency_halfwidth_Hz"]): Q(r["normalized_ratio_squared"])
             for r in observed["reading_window_comparisons"] if Q(r["speed_halfwidth_rpm"]) == 0}
    output = []
    for pitch, measured in sorted(groups.items()):
        for text in plan["frequency_halfwidths_Hz"]:
            proof = solve(measured, Q(text))
            base = first[pitch, text]
            require(Q(0) < Q(proof["q"]) <= base, "joint optimum obeys the prior first-mode bound")
            output.append({"pitch_deg": pitch, "frequency_halfwidth_Hz": text, "observations": len(measured),
                           "first_mode_q": str(base), "joint": proof})
    return marker | {"measured_rows": sum(map(len, groups.values())), "fits": output}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh joint Hunter curvature study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned joint curvature method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(*inputs, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first joint curvature outcome")
    if args.action == "replay":
        require(result.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical joint curvature replay")
        print(args.study_sha256)
    else:
        from audit_joint_curvature import audit
        proof = audit(*inputs, load(result), marker)
        sys.stdout.buffer.write(encode(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
