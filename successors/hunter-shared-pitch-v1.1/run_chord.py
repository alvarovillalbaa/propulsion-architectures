"""Use the active first-mode chord to close the independent speed window."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-shared-pitch-v1")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_shared_pitch as prior
from run_shared_pitch import claim, digest, encode, load, require


def bind():
    plan = load(HERE / "protocol.json")
    inherited, method = prior.bind()
    before = PARENT / "results/study.json"
    first = PARENT / "results/first-attempt.json"
    require(load(prior.FREEZE) == method and digest(prior.FREEZE) == plan["parent_freeze_sha256"]
            and digest(before) == plan["parent_study_sha256"]
            and load(first)["freeze_sha256"] == plan["parent_freeze_sha256"], "pinned first shared-pitch result")
    source = load(before)
    freeze = {"study": plan["study"], "parent_freeze_sha256": plan["parent_freeze_sha256"],
              "parent_study_sha256": plan["parent_study_sha256"],
              "inherited_receipt_sha256": method["speed_window_receipt_sha256"],
              "inherited_files_sha256": {str((PARENT/name).relative_to(OWNER)): h for name, h in method["files_sha256"].items()}
              | method["inherited_files_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in
                              ("protocol.json", "README.md", "run_chord.py", "audit_chord.py")}}
    return plan, inherited, source, freeze


def setting(plan, inherited, before):
    observed, _ = prior.read_observations(inherited["pitches_deg"])
    p = plan["active_pitch_deg"]
    a,b,c = plan["chord_rpm"]
    active = before["fits"]["coupled_printed"]["dual_multipliers"]
    require(all(active.get(label) for label in (f"read_low/{p}/{a}", f"read_high/{p}/{b}", f"read_low/{p}/{c}")),
            "registered active native chord")
    h = Q(inherited["speed_halfwidth_rpm"])
    shifted = {rpm: {"low": rpm-h, "high": rpm+h}[role]
               for rpm, role in zip(plan["chord_rpm"], plan["endpoints"], strict=True)}
    moved = {pitch: {(shifted.get(rpm, rpm) if pitch == p else rpm): f for rpm, f in rows.items()}
             for pitch, rows in observed.items()}
    return observed, shifted, moved


def lower_bound(plan, inherited, observed, shifted):
    a,b,c = plan["chord_rpm"]
    sa,sb,sc = (Q(shifted[x], 60)**2 for x in (a,b,c))
    f0,f1,f2 = (observed[plan["active_pitch_deg"]][x] for x in (a,b,c))
    w = (sb-sa)/(sc-sa)
    d = Q(inherited["frequency_halfwidth_Hz"])
    gap = (1-w)*(f0-d)**2 + w*(f2-d)**2 - (f1+d)**2
    return max(0, gap/2)


def evaluate(plan, inherited, before, marker):
    observed, shifted, moved = setting(plan, inherited, before)
    lo = lower_bound(plan, inherited, observed, shifted)
    conservative = inherited | {"sin_upper": plan["sin_lower"]}
    speeds, indexes, rows, count = prior.constraints(conservative, moved, "coupled_printed")
    x, dual, pivots = prior.maximize_first(rows, count)
    hi = Q(inherited["objective_offset_Hz_squared"])-x[0]
    require(0 <= lo <= hi, "ordered global lower and feasible upper bounds")
    fit = {"extra_Hz_squared": str(hi), "ordinates_Hz_squared": {str(p): [str(x[by_speed[s]]) for s in speeds]
                                                                  for p, by_speed in indexes.items()},
           "dual_multipliers": {label: str(v) for (label, _, _), v in zip(rows, dual, strict=True) if v},
           "inequalities": len(rows), "pivots": pivots}
    return marker | {"speed_window_minimum_Hz_squared": [str(lo), str(hi)],
                     "adjusted_speeds_rpm": {str(k): str(v) for k,v in shifted.items()},
                     "knots_rpm": list(map(str, speeds)), "attaining_fit": fit,
                     "exact": lo == hi}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh chord closure")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned chord closure method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256,
              "parent_study_sha256": freeze["parent_study_sha256"]}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(*inputs, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned chord closure outcome")
    if args.action == "replay":
        require(result.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical chord closure replay")
        print(args.study_sha256)
    else:
        from audit_chord import audit
        sys.stdout.buffer.write(encode(audit(*inputs, load(result), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
