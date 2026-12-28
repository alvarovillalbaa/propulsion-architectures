"""Certify an offset frontier and a shared-pitch exclusion for Hunter data."""

import argparse
from fractions import Fraction as Q
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ANCESTOR = HERE.with_name("hunter-twisted-blade-v1")
CURVATURE = HERE.with_name("hunter-first-mode-curvature-v1")
SHARED = HERE.with_name("hunter-shared-pitch-v1")
RESULT = OWNER/"docs/results/2026"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(ANCESTOR))
from run import digest, load, require


def encode(value):
    return (json.dumps(value,default=str,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def claim(path, value):
    with path.open("xb") as file:
        file.write(encode(value))


def bind():
    plan = load(HERE/"protocol.json")
    sources = {}
    receipts = [(RESULT/"12-02/hunter-first-mode-curvature-verification.json","curvature_verification_sha256"),
                (RESULT/"12-03/hunter-shared-pitch-verification.json","shared_pitch_verification_sha256")]
    for path, key in receipts:
        proof = load(path)
        pin = plan[key]
        require(digest(path) == pin and proof["status"] == "PASS" and proof["gitless"], "verified inherited proofs")
        for name,value in (proof["files_sha256"] | {str(path.relative_to(OWNER)):pin}).items():
            src = OWNER/name
            require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == value, "confined pinned sources")
            require(sources.setdefault(name,value) == value, "consistent shared dependencies")
    spec = importlib.util.spec_from_file_location("curvature_parent",CURVATURE/"run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    old_plan,groups,old_method = module.bind()
    require(load(CURVATURE/"freeze.json") == old_method and sum(map(len,groups.values())) == plan["expected_first_mode_rows"]
            and Q(plan["frequency_halfwidth_Hz"]) == Q(old_plan["speed_only_frequency_halfwidth_Hz"]),
            "same original first-mode roster and frequencies")
    earlier = load(CURVATURE/"results/study.json")
    forcing = [rec["forcing_rpm"] for rec in earlier["speed_only_comparisons"] if rec["pitch_deg"] == plan["active_pitch_deg"]]
    require(forcing == [plan["active_triplet_rpm"]], "active chord was identified in the predecessor")
    names = ("README.md","protocol.json","run_common_zero.py","audit_common_zero.py")
    method = {"study":plan["study"],"source_sha256":sources,"files_sha256":{n:digest(HERE/n) for n in names}}
    return plan,groups,load(SHARED/"protocol.json"),method


def polynomial(triple, moves, d):
    (x,l),(y,m),(z,r) = triple
    a,b,c = (Q(v)+j for v,j in zip((x,y,z),moves,strict=True))
    e,f = (b-a)*(b+a),(c-a)*(c+a)
    g,h = 2*(b-a),2*(c-a)
    one,two,three = l-d,m+d,r-d
    q0,q1 = one*one-two*two,three*three-one*one
    p0,p1 = 2*(one-two),2*(three-one)
    return (f*q0+e*q1,h*q0+g*q1),(f*p0+e*p1,h*p0+g*p1)


def at(vector,x):
    return sum(c*x**n for n,c in enumerate(vector))


def product_linear(a,b):
    return a[0]*b[0],a[0]*b[1]+a[1]*b[0],a[1]*b[1]


def correction(poly,b):
    a,c = poly
    require(at(c,b) < 0, "positive frequency shift helps the active chord")
    return -at(a,b)/at(c,b)


def support(plan,pitch,h):
    a,b,c = plan["active_triplet_rpm"]
    return {a:h,b:-h,c:h} if pitch == plan["active_pitch_deg"] else {}


def witness(module, plan, groups, h, b, t, d):
    out = {}
    for pitch,rows in groups.items():
        moves = support(plan,int(pitch),h)
        speeds = [Q(n)+b+moves.get(n,0) for n,_ in rows]
        require(speeds[0]>0 and all(f+t-d>0 for _,f in rows),"positive corrected coordinates")
        lower = [(n*n,(f+t-d)**2) for n,(_,f) in zip(speeds,rows,strict=True)]
        values = module.least_concave_majorant(lower)
        require(all(y <= (f+t+d)**2 for y,(_,f) in zip(values,rows,strict=True)),"attaining curves stay in corrected windows")
        out[pitch] = [[n,y] for n,y in zip(speeds,values,strict=True)]
    return out


def frontier(plan,groups,h,d):
    active = tuple(row for row in groups[str(plan["active_pitch_deg"])] if row[0] in plan["active_triplet_rpm"])
    a,c = poly = polynomial(active,(h,-h,h),d)
    zero = -a[0]/a[1]
    require(zero < 0 and a[1] > 0 and c[0] < 0 and at(c,zero)<0 and
            correction(poly,zero) == 0 and correction(poly,Q(0)) > 0, "complete positive-offset branch")
    require(all(rr[0][0]+zero-h>0 and rr[0][1]>d for rr in groups.values()), "valid interval of corrected readings")
    certificates = []
    for pitch,rows in groups.items():
        moves = support(plan,int(pitch),h)
        for trip in combinations(rows,3):
            p,q = polynomial(trip,[moves.get(n,0) for n,_ in trip],d)
            residual = tuple(x-y for x,y in zip(product_linear(q,a),product_linear(p,c),strict=True))
            clocks = [zero,Q(0)]
            if residual[2] < 0:
                peak = -residual[1]/(2*residual[2])
                if zero < peak < 0:
                    clocks.append(peak)
            maximum = max(at(residual,b) for b in clocks)
            require(maximum <= 0,"whole frontier has a simultaneous reading witness")
            certificates.append({"pitch_deg":int(pitch),"triple_rpm":[n for n,_ in trip],"residual_coefficients":residual,
                                 "upper":maximum})
    return poly,zero,certificates


def angular_exclusion(plan,groups,shared,h,d,poly):
    req = plan["angular_witness"]
    a,z = (req[k] for k in ("higher_speed_printed_rpm","lower_speed_printed_rpm"))
    pa,pz = (req[k] for k in ("higher_speed_pitch_deg","lower_speed_pitch_deg"))
    f0,fz = (dict(groups[str(p)])[n] for p,n in ((pa,a),(pz,z)))
    sine = Q(shared["sin_upper"][str(abs(pa-pz))])
    start,end = plan["shared_pitch_speed_offset_box_rpm"]
    lo,hi = map(Q,plan["shared_pitch_frequency_offset_box_Hz"])
    step = plan["shared_pitch_speed_partition_rpm"]
    records = []
    for s in range(start,end,step):
        e = min(s+step,end)
        low = max(lo,correction(poly,Q(s)))
        if low > hi:
            records.append({"speed_offsets_rpm":[s,e],"reason":"chord_excludes_frequency_box"})
            continue
        x,y = Q(a+e+h,60)**2,Q(z+s-h,60)**2
        require(0 < y < x and a-h > z+h and min(f0,fz)+lo-d>0, "positive ordered angular denominators")
        bound = min((f0+t-d)**2/x-(fz+t+d)**2/y for t in (low,hi))
        require(bound > sine,"angular comparison excludes the remaining joint correction box")
        records.append({"speed_offsets_rpm":[s,e],"reason":"angular_exclusion","remaining_frequency_offsets_Hz":[low,hi],
                        "angular_margin_lower":bound-sine})
    return {"sine_upper":sine,"speed_bins":records,"minimum_angular_margin":min(
        row["angular_margin_lower"] for row in records if row["reason"] == "angular_exclusion")}


def build(plan,groups,shared,marker):
    spec = importlib.util.spec_from_file_location("curvature_witness",CURVATURE/"run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    records = []
    d = Q(plan["frequency_halfwidth_Hz"])
    for h in map(Q,plan["independent_speed_halfwidth_rpm"]):
        poly,zero,certs = frontier(plan,groups,h,d)
        points = []
        for allowance in plan["reported_common_speed_allowances_rpm"]:
            b = max(-Q(allowance),zero)
            t = correction(poly,b)
            require(t >= 0,"nonnegative minimum absolute frequency correction")
            points.append({"common_speed_allowance_rpm":allowance,"speed_correction_rpm":b,"frequency_correction_Hz":t,
                           "attaining_first_mode_curves":witness(module,plan,groups,h,b,t,d)})
        records.append({"independent_speed_halfwidth_rpm":h,"pure_speed_required_rpm":-zero,
                        "pure_frequency_required_Hz":correction(poly,Q(0)),"active_chord_coefficients":poly,
                        "frontier_witness_certificates":certs,"sampled_allowances":points,
                        "shared_pitch_exclusion":angular_exclusion(plan,groups,shared,h,d,poly)})
    return marker | {"arms":records}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        require(not OUT.exists(),"fresh calibration-offset study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned Hunter zero-offset method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    require(load(first) == marker and digest(study) == args.study_sha256,"pinned Hunter zero-offset outcome")
    if args.action == "replay":
        require(encode(build(*inputs,marker)) == study.read_bytes(),"byte-identical zero-offset replay")
        print(args.study_sha256)
    else:
        from audit_common_zero import audit
        sys.stdout.buffer.write(encode(audit(*inputs,load(study),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
