"""Certify a concavity discrepancy against archived fundamental frequencies."""

import argparse
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-twisted-blade-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hunter-twisted-blade-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
sys.path.insert(0, str(PARENT))
from run import claim, digest, encode, load, records, require


def bind():
    plan = load(HERE / "protocol.json")
    receipt = load(RECEIPT)
    require(digest(RECEIPT) == plan["parent_receipt_sha256"] and receipt["status"] == "PASS",
            "pinned parent verification")
    source = receipt["files_sha256"]
    require(all(digest(OWNER / p) == h for p, h in source.items()), "parent payload matches receipt")
    ancestor = "successors/hunter-twisted-blade-v1/observations.csv"
    require(ancestor in source, "parent measurement table is a verified input")
    rows = {pitch: [] for pitch in plan["observed_counts_by_pitch_deg"]}
    for row in records("observations.csv"):
        if row["mode"] == "1" and row["observed_Hz"]:
            rows[row["pitch_deg"]].append((int(row["rpm"]), Q(row["observed_Hz"])))
    for pitch, points in rows.items():
        points.sort()
        require(len(points) == plan["observed_counts_by_pitch_deg"][pitch], "complete first-mode roster")
        require(all(a[0] < b[0] and a[1] < b[1] for a, b in zip(points, points[1:])),
                "speeds and frequencies strictly increasing within each pitch")
    method = {
        "study": plan["study"],
        "files_sha256": {
            p: digest(HERE / p) for p in ("run.py", "audit_curvature.py", "README.md", "protocol.json")
        },
        "bound_owner_files_sha256": source | {str(RECEIPT.relative_to(OWNER)): digest(RECEIPT)},
    }
    return plan, rows, method


def chord(x, left, right):
    a, ya = left
    c, yc = right
    return ya + Q(x - a, c - a) * (yc - ya)


def preferred_speeds(triple, width):
    (a, _), (b, _), (c, _) = triple
    return a + width, b - width, c + width


def triplet_ratio(triple, rounding, width):
    (_, left), (_, middle), (_, right) = triple
    a, b, c = preferred_speeds(triple, width)
    y = chord(b**2, (a**2, (left - rounding)**2), (c**2, (right - rounding)**2))
    return (middle + rounding)**2 / y


def least_concave_majorant(points):
    hull = []
    for x, y in points:
        while len(hull) >= 2 and hull[-1][1] <= chord(hull[-1][0], hull[-2], (x, y)):
            hull.pop()
        hull.append((x, y))
    answer = []
    segment = 0
    for x, _ in points:
        while x > hull[segment + 1][0]:
            segment += 1
        answer.append(chord(x, hull[segment], hull[segment + 1]))
    return answer


def witness(rows, d, h, q, limiting):
    selection = dict(zip((x for x, _ in limiting), preferred_speeds(limiting, h))) if limiting else {}
    speeds = [selection.get(x, x) for x, _ in rows]
    require(speeds[0] > 0 and all(a < b for a, b in zip(speeds, speeds[1:])), "witness speed order")
    lower = [(n**2, q * (f - d)**2) for n, (_, f) in zip(speeds, rows, strict=True)]
    values = least_concave_majorant(lower)
    require(all(y <= (f + d)**2 for y, (_, f) in zip(values, rows, strict=True)),
            "one common attaining speed and frequency witness")
    return [[x, str(n), str(y)] for (x, _), n, y in zip(rows, speeds, values, strict=True)]


def speed_requirement(triple, rounding):
    (a, left), (b, middle), (c, right) = triple
    floor = (left - rounding)**2
    weight = ((middle + rounding)**2 - floor) / ((right - rounding)**2 - floor)
    require(weight > 0, "positive end-to-middle reading margin")
    numerator = (a + b) * (b - a) - weight * (c - a) * (c + a)
    return numerator / (2 * ((a + b) + weight * (c - a)))


def explore(plan, groups, mark):
    comparisons = []
    speed_only = []
    speed_rounding = Q(plan["speed_only_frequency_halfwidth_Hz"])
    for pitch, rows in groups.items():
        triples = list(combinations(rows, 3))
        for window in plan["reading_windows"]:
            d, h = Q(window["frequency_halfwidth_Hz"]), Q(window["speed_halfwidth_rpm"])
            require(d >= 0 and h >= 0 and rows[0][1] > d, "positive admitted frequencies")
            require(rows[0][0] > h and all(b[0] - a[0] > 2 * h for a, b in zip(rows, rows[1:])),
                    "strictly separated speed windows")
            limiting = min(triples, key=lambda tri: triplet_ratio(tri, d, h))
            q = min(Q(1), triplet_ratio(limiting, d, h))
            limiting = limiting if q < 1 else ()
            comparisons.append({
                "pitch_deg": int(pitch), **window, "triplets": len(triples),
                "normalized_ratio_squared": str(q),
                "forcing_rpm": [x for x, _ in limiting],
                "witness": witness(rows, d, h, q, limiting),
            })
        limiting = max(triples, key=lambda tri: speed_requirement(tri, speed_rounding))
        h = max(Q(0), speed_requirement(limiting, speed_rounding))
        limiting = limiting if h > 0 else ()
        speed_only.append({
            "pitch_deg": int(pitch), "minimum_speed_halfwidth_rpm": str(h),
            "forcing_rpm": [x for x, _ in limiting],
            "witness": witness(rows, speed_rounding, h, Q(1), limiting),
        })
    return mark | {"reading_window_comparisons": comparisons, "speed_only_comparisons": speed_only}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, groups, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh concavity study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(load(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned concavity method")
    mark = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, mark)
    else:
        require(digest(result) == args.study_sha256 and load(first) == mark, "pinned first concavity outcome")
    if args.action == "audit":
        from audit_curvature import audit
        info = audit(plan, groups, mark, load(result))
        sys.stdout.buffer.write(encode(info | {"study_sha256": args.study_sha256}))
        return
    value = explore(plan, groups, mark)
    if args.action == "capture":
        claim(result, value)
    else:
        require(result.read_bytes() == encode(value), "byte-identical exact concavity replay")
    print(digest(result))


if __name__ == "__main__":
    main()
