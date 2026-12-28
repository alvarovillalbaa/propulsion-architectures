"""Determine which single-reading changes can reconcile the Hunter shape test."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hunter-joint-speed-window-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-joint-speed-window-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_speed_window as parent
from run_speed_window import claim, digest, encode, joint, load, maximize_first, require


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["speed_window_receipt_sha256"]
    require(pin == digest(RECEIPT), "pinned speed-window receipt")
    proof = load(RECEIPT)
    require(proof["status"] == proof["independent_audit"]["status"] == "PASS" and proof["exact_replay"],
            "verified inherited speed-window study")
    for path, expected in proof["files_sha256"].items():
        src = OWNER / path
        require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified parent input")
    (previous, measured, _), method = parent.bind()
    before = PARENT / "results/study.json"
    require(load(PARENT / "freeze.json") == method and proof["freeze_sha256"] == digest(PARENT / "freeze.json")
            and proof["study_sha256"] == digest(before)
            and all(plan[k] == previous[k] for k in ("frequency_halfwidth_Hz", "independent_speed_halfwidth_rpm")),
            "same verified allowances and measurements")
    files = ("protocol.json", "README.md", "run_single.py", "audit_single.py")
    freeze = {"study": plan["study"], "speed_window_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, measured, load(before), freeze


def fixed_program(measured, chosen, omitted, delta):
    p = [(rank, chosen[s], f) for rank, s, f in measured]
    speeds, rows = joint.constraints(p, delta)
    rank, speed, _ = omitted
    labels = {f"{side}_{rank}_{chosen[speed]}" for side in ("lower", "upper")}
    return speeds, [row for row in rows if row[0] not in labels]


def fixed(measured, chosen, omitted, delta):
    speeds, program = fixed_program(measured, chosen, omitted, delta)
    values, _, _ = maximize_first(program, 1+2*len(speeds))
    return values, speeds, program, dict(chosen)


def search(measured, omitted, delta, width, reference, initial):
    speeds = sorted({s for _,s,_ in measured})
    best = initial
    checked = 1
    if best[0][0] == 1:
        return best, checked
    used = {s: Q(t) for s,t,_,_ in reference["attainable"]["readings"]}
    if used != best[3]:
        trial = fixed(measured, used, omitted, delta)
        checked += 1
        if trial[0][0] > best[0][0]:
            best = trial
    for _ in range(2):
        for s in speeds:
            if best[0][0] == 1:
                return best, checked
            start = best[3]
            for value in (s-width,s+width):
                if value == start[s]:
                    continue
                trial = fixed(measured, start | {s:value}, omitted, delta)
                checked += 1
                if trial[0][0] > best[0][0]:
                    best = trial
    return best, checked


def witness(values, chosen):
    n = len(chosen)
    return [[s, chosen[s], values[i], values[n+i]] for i,s in enumerate(sorted(chosen),1)]


def nearest_correction(best, omitted, delta):
    values,speeds,program,chosen = best
    rank,s,f = omitted
    z = (rank-1)*len(speeds)+speeds.index(chosen[s])
    v = values[1:]
    lo, hi = (f-delta)**2, (f+delta)**2
    if lo <= v[z] <= hi:
        return {"direction":"none", "witness":witness(values, chosen), "absolute_extra_nHz":[0,0]}
    direction = 1 if v[z]<lo else -1
    n = len(v)
    displacements = []
    for name,row,bound in program:
        coeff = row[1:]
        slack = bound-row[0]-sum(a*b for a,b in zip(coeff,v,strict=True))
        displacements.append((name,[Q(0),*coeff,*(-c for c in coeff)],slack))
    for i,base in enumerate(v):
        terms = [Q(0)]*(1+2*n)
        terms[1+i],terms[1+n+i] = Q(-1),Q(1)
        displacements.append((f"nonnegative_{i}",terms,base))
    objective = [Q(0)]*(1+2*n)
    objective[0],objective[1+z],objective[1+n+z] = Q(1),-direction,direction
    displacements.append(("objective",objective,Q(0)))
    result,dual,_ = maximize_first(displacements,1+2*n)
    fitted = [base+u-w for base,u,w in zip(v,result[1:1+n],result[1+n:],strict=True)]
    require(fitted[z] == v[z]+direction*result[0] and (fitted[z]<lo if direction==1 else fitted[z]>hi),
            "one-sided fixed-placement optimum outside the original window")
    return {"direction":"down" if direction==1 else "up", "witness":witness([Q(1),*fitted],chosen),
            "starting_witness":witness(values,chosen), "squared_objective_step":result[0],
            "dual":{row[0]:w for row,w in zip(displacements,dual,strict=True) if w},
            "absolute_extra_nHz":extra_nhz(fitted[z],f,delta)}


def extra_nhz(squared, f, delta):
    scale = 10**9
    a = isqrt(squared.numerator * scale**2 // squared.denominator)
    b = a + (Q(a*a,scale**2) != squared)
    lo,hi = int((f-delta)*scale),int((f+delta)*scale)
    return [max(0,lo-b,a-hi),max(0,lo-a,b-hi)]


def build(plan, measured, inherited, marker):
    delta,width = map(Q,(plan["frequency_halfwidth_Hz"],plan["independent_speed_halfwidth_rpm"]))
    by_pitch = {fit["pitch_deg"]:fit for fit in inherited["fits"]}
    results = []
    for pitch,rows in sorted(measured.items()):
        centers = {s:Q(s) for _,s,_ in rows}
        prior = by_pitch[pitch]
        for omitted in rows:
            rank,s,f = omitted
            base = {"pitch_deg":pitch,"mode":rank,"rpm":s,"observed_Hz":f}
            if Q(prior["attainable"]["q"])==1:
                results.append(base | {"status":"compatible","placements_checked":0,"attained_q":"1",
                                       "correction":{"direction":"none","absolute_extra_nHz":[0,0],
                                                     "witness":prior["attainable"]["readings"]}})
                continue
            if pitch==20 and rank==2:
                results.append(base | {"status":"excluded","certificate":"inherited_first_mode_only"})
                continue
            initial = fixed(rows,centers,omitted,delta)
            upper = None
            if initial[0][0]<1:
                remaining = [row for row in rows if row!=omitted]
                seed = joint.solve(remaining,delta)["q"]
                upper = parent.relaxed(remaining,delta,Q(seed),width)
                base |= {"relaxation_seed":seed,"relaxation":upper}
                if Q(upper["q"])<1:
                    results.append(base | {"status":"excluded","certificate":"independent_speed_relaxation"})
                    continue
            reached,trials = search(rows,omitted,delta,width,prior,initial)
            candidate = {"placements_checked":trials,"attained_q":reached[0][0]}
            if reached[0][0]==1:
                results.append(base | candidate | {"status":"compatible","correction":nearest_correction(reached,omitted,delta)})
            else:
                results.append(base | candidate | {"status":"unresolved","best_witness":witness(reached[0],reached[3])})
    summary = {str(p):dict(Counter(card["status"] for card in results if card["pitch_deg"]==p)) for p in sorted(measured)}
    return marker | {"results":results,"summary":summary}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh single-reading Hunter study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE)==args.freeze_sha256 and load(FREEZE)==method,"pinned single-reading method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    require(load(first)==marker and digest(study)==args.study_sha256,"pinned single-reading result")
    if args.action=="audit":
        from audit_single import audit
        sys.stdout.buffer.write(encode(audit(*inputs,load(study),marker) | {"study_sha256":args.study_sha256}))
    else:
        require(study.read_bytes()==encode(build(*inputs,marker)),"byte-identical single-reading replay")
        print(args.study_sha256)


if __name__=="__main__":
    main()
