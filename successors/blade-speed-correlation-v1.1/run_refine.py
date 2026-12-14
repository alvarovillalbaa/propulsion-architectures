"""Refine only the fixed rotating triples whose first result straddles 1 mHz."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-speed-correlation-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/blade-speed-correlation-first-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"
sys.path.insert(0, str(PARENT))
import run_correlation as correlation
from run_correlation import claim, digest, encode, need, read


def bind():
    plan = read(HERE/"protocol.json")
    pin = plan["parent_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned first correlation receipt")
    proof = read(RECEIPT)
    _, settings, bound, roles, previous, inherited, method = correlation.bind()
    need(proof["status"] == proof["independent_audit"]["status"] == "PASS" and proof["exact_replay"]
         and all(digest(OWNER/p) == h for p, h in proof["files_sha256"].items())
         and read(PARENT/"freeze.json") == method and digest(PARENT/"freeze.json") == proof["freeze_sha256"]
         and digest(PARENT/"results/study.json") == proof["study_sha256"], "same frozen first correlation result")
    files = ("protocol.json", "README.md", "run_refine.py")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE/p) for p in files}}
    return plan, settings, bound, roles, previous, inherited, read(PARENT/"results/study.json"), freeze


def selection(plan, settings, roles, previous, inherited, first):
    threshold = Q(plan["decision_halfwidth_Hz"])
    w, = plan["absolute_width_millirpm"]
    d, = plan["maximum_pair_separation_millirpm"]
    retained, selected = {}, []
    for role, old, pred, row in zip(roles, previous["roles"], inherited["roles"], first["roles"], strict=True):
        names = []
        for mode, arm in row["arms"].items():
            if Q(arm["nominal_speed_rpm"]) != plan["nominal_rpm"]:
                continue
            found = next(p for p in arm["probes"] if (p["absolute_width_millirpm"], p["maximum_pair_separation_millirpm"]) == (w, d))
            lower, upper = map(Q, found["error_halfwidth_Hz"])
            key = (*role, mode)
            if lower <= threshold < upper:
                names.append(mode)
            else:
                retained[key] = lower, upper
        if names:
            narrowed = settings | {"gain_modes": names}
            selected.append((narrowed, [role], {"profiles": previous["profiles"], "roles": [old]},
                             {"profiles": inherited["profiles"], "roles": [pred]}))
    need(sum(len(row[0]["gain_modes"]) for row in selected) == plan["unresolved_cases"]
         and len(retained) == plan["already_resolved_cases"], "complete rotating threshold roster")
    return retained, selected


def combine(plan, retained, rows):
    probes = dict(retained)
    for row in rows:
        for mode, arm in row["arms"].items():
            key = row["spring_index"], row["material_ppm"], mode
            probe, = arm["probes"]
            need(key not in probes, "one final certificate per rotating case")
            probes[key] = tuple(map(Q, probe["error_halfwidth_Hz"]))
    need(len(probes) == plan["unresolved_cases"]+plan["already_resolved_cases"], "all five fixed rotating triples")
    lower, upper = (min(r[i] for r in probes.values()) for i in (0, 1))
    e = Q(plan["decision_halfwidth_Hz"])
    return {"common_error_halfwidth_Hz": [lower, upper],
            "decision": "attainable" if lower > e else "excluded" if upper <= e else "unresolved",
            "per_case_halfwidth_Hz": {f"{i}/{m}/{mode}": v for (i, m, mode), v in sorted(probes.items())}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, settings, bound, roles, previous, inherited, first, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh 1 mHz threshold refinement")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned threshold refinement method")
    mark = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    attempt, result = OUT/"first-attempt.json", OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(attempt, mark)
    else:
        need(read(attempt) == mark and digest(result) == args.study_sha256, "pinned first refined result")
    retained, selected = selection(plan, settings, roles, previous, inherited, first)
    if args.action == "audit":
        from audit_correlation import audit
        saved = read(result)
        parts = saved["refined_blocks"]
        counts = Counter()
        for (t, r, p, i), block in zip(selected, parts, strict=True):
            summary = audit(plan, t, bound, r, p, i, block, mark)
            need(summary.pop("status") == "PASS", "independent refined speed proof")
            counts.update(summary)
        outcome = combine(plan, retained, [row for b in parts for row in b["roles"]])
        need(encode(outcome) == encode(saved["comparison"]) and all(saved[k] == v for k, v in mark.items()),
             "same five-case resolution")
        sys.stdout.buffer.write(encode({"status": "PASS", "decision": outcome["decision"], **counts,
                                        "study_sha256": args.study_sha256}))
        return
    blocks = [correlation.evaluate(plan, t, bound, r, p, i, mark) for t, r, p, i in selected]
    outcome = combine(plan, retained, [row for block in blocks for row in block["roles"]])
    value = mark | {"refined_blocks": blocks, "comparison": outcome}
    if args.action == "capture":
        claim(result, value)
    else:
        need(result.read_bytes() == encode(value), "byte-identical 1 mHz threshold refinement")
    print(digest(result))


if __name__ == "__main__":
    main()
