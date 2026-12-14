"""Invert additive observation uncertainty at six inherited blade settings."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("blade-speed-mismatch-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/blade-speed-mismatch-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"
FILES = ("protocol.json","README.md","run_reading.py","audit_reading.py","tests/test_reading.py")

sys.path.insert(0,str(PARENT))
import run_mismatch as mismatch
from run_mismatch import claim, digest, direct, encode, need, read


def bind():
    plan = read(HERE/"protocol.json")
    pin = plan["mismatch_receipt_sha256"]
    need(digest(RECEIPT)==pin,"pinned speed-mismatch receipt")
    receipt = read(RECEIPT)
    need(receipt["status"]==receipt["independent_audit"]["status"]=="PASS" and receipt["exact_replay"]
         and all(digest(OWNER/p)==h for p,h in receipt["files_sha256"].items()),"verified mismatch evidence")
    settings,bound,roles,previous,old_method = mismatch.bind()
    path = PARENT/"results/study.json"
    need(digest(path)==receipt["study_sha256"] and digest(PARENT/"freeze.json")==receipt["freeze_sha256"]
         and read(PARENT/"freeze.json")==old_method and settings["width_scale_per_rpm"]==1000,
         "same measured comparison conventions and model cases")
    saved = read(path)
    freeze = {"study":plan["study"],"mismatch_receipt_sha256":pin,
              "files_sha256":{p:digest(HERE/p) for p in FILES}}
    return plan,settings,bound,roles,previous,saved,freeze


def tile_upper(a,c,l,u,fast,slow):
    rise = max(0,fast-slow)
    sum_bound = (l*l*a-u*u*c-l*u*rise)/(l+u)
    return min(l*a-u*fast,l*slow-u*c,sum_bound)/2


def refine(plan,comparison,width,zero_witness=None):
    q,r = speeds = comparison.band(width)
    a = comparison.frequency(0,Q(1),Q(1),q)
    c = comparison.frequency(2,Q(0),Q(0),r)
    l,u = comparison.l,comparison.u
    target = Q(plan["target_error_width_Hz"])

    def rectangle(box):
        x,y,z,w = box
        fast = comparison.frequency(1,x,y,r)
        slow = comparison.frequency(1,z,w,q)
        upper = tile_upper(a["Hz"][1],c["Hz"][0],l,u,fast["Hz"][0],slow["Hz"][1])
        return {"box":box,"fast_soft":fast,"slow_stiff":slow,"error_upper_Hz":upper}

    best = None

    def witness(s,t):
        nonlocal best
        _,proof = comparison.compare_middle(s,t,speeds,a,c)
        value = min(proof["gap_lower_Hz"])/2
        if best is None or value > best[0]:
            best = value,proof
        return proof["gap_lower_Hz"]

    # The earlier attaining middle is a helpful start, with no role in the upper bound.
    if zero_witness is not None:
        witness(*map(Q,zero_witness))
    root = rectangle((Q(0),Q(0),Q(1),Q(1)))
    lo,hi = Q(0),Q(1)
    for _ in range(plan["maximum_diagonal_probes"]):
        mid = (lo+hi)/2
        first,second = witness(mid if comparison.material else Q(0),mid)
        if first < second:
            hi = mid
        else:
            lo = mid
        if root["error_upper_Hz"]-best[0]<=target:
            break
    active = [(root,0)]
    for _ in range(plan["maximum_middle_splits"]):
        pick = max(range(len(active)),key=lambda i:active[i][0]["error_upper_Hz"])
        row,depth = active[pick]
        if row["error_upper_Hz"]-best[0]<=target:
            break
        active.pop(pick)
        x,y,z,w = row["box"]
        sx,sy = (x+z)/2,(y+w)/2
        if comparison.material and depth%2:
            boxes = ((x,y,sx,w),(sx,y,z,w))
        else:
            boxes = ((x,y,z,sy),(x,sy,z,w))
        for box in boxes:
            bx,by,bz,bw = box
            witness((bx+bz)/2 if comparison.material else Q(0),(by+bw)/2)
            active.append((rectangle(box),depth+1))
    tiles = [row for row,_ in active]
    upper = max(row["error_upper_Hz"] for row in tiles)
    need(best[0]<=upper,"ordered optimum enclosure")
    return {"width_millirpm":width,"speeds_rpm":speeds,"outboard":a,"complement":c,
            "witness":best[1],"tiles":tiles,"signed_error_halfwidth_Hz":[best[0],upper],
            "target_met":upper-best[0]<=target,
            "zero_additive_status":"excluded" if upper<=0 else "attainable" if best[0]>0 else "unresolved"}


def evaluate(plan,settings,bound,roles,previous,saved,marker):
    base,inputs,_ = bound
    _,geometry,_,steady,_ = inputs
    pi = tuple(map(Q,steady["pi_enclosure"]))
    scale = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    cases = direct.shared.spring_cases(inputs)
    profiles = previous["profiles"]
    rows = []
    for (index,material),old,prior in zip(roles,previous["roles"],saved["roles"],strict=True):
        solver = direct.DirectStudy(base,cases[index])
        arms = {}
        for mode in settings["gain_modes"]:
            comparison = mismatch.Compare(settings,solver,profiles,material,old["arms"][mode],mode,scale,pi)
            earlier = prior["arms"][mode]["lower"]["middle"]
            values = [refine(plan,comparison,w,earlier) for w in plan["widths_millirpm"]]
            need(values[0]["signed_error_halfwidth_Hz"][0]>Q(settings["reading_error_Hz"]),
                 "preserves the matched-speed 10 mHz witness")
            arms[mode] = values
            print(f"Finished {index}/{material} {mode}",file=sys.stderr,flush=True)
        rows.append({"spring_index":index,"material_ppm":material,"arms":arms})
    return marker | {"profiles":profiles,"roles":rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,settings,bound,roles,previous,saved,freeze = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh reading budget study")
        claim(FREEZE,freeze)
        print(digest(FREEZE))
        return
    need(digest(FREEZE)==args.freeze_sha256 and read(FREEZE)==freeze,"pinned reading budget method")
    marker = {"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
    else:
        need(read(first)==marker and digest(study)==args.study_sha256,"pinned first reading budget outcome")
    if args.action=="audit":
        from audit_reading import audit
        receipt = audit(plan,settings,bound,roles,previous,read(study),marker)
        sys.stdout.buffer.write(encode(receipt | {"study_sha256":args.study_sha256}))
        return
    result = evaluate(plan,settings,bound,roles,previous,saved,marker)
    if args.action=="capture":
        claim(study,result)
    else:
        need(study.read_bytes()==encode(result),"byte-identical reading budget replay")
    print(digest(study))


if __name__=="__main__":
    main()
