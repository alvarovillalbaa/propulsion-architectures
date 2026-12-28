"""Certify exact order-only error floors for the archived Hunter measurements."""

import argparse
from fractions import Fraction as Q
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("hunter-twisted-blade-v1")
RECEIPT = OWNER/"docs/results/2026/12-02/hunter-twisted-blade-verification.json"
TOOL = OWNER/"tools/verify_hunter_pitch_order_export.py"
OUT = HERE/"results"
FREEZE = HERE/"freeze.json"
sys.path.insert(0,str(PREVIOUS))
from run import bind as bind_parent, claim, digest, encode, load, records, require


def bind():
    plan = load(HERE/"protocol.json")
    receipt = load(RECEIPT)
    require(digest(RECEIPT)==plan["parent_receipt_sha256"] and receipt["status"]=="PASS", "pinned predecessor verification")
    parent_files = receipt["files_sha256"]
    require(all(digest(OWNER/p)==h for p,h in parent_files.items()),"same checked input payload")
    *_, frozen = bind_parent()
    require(frozen==load(PREVIOUS/"freeze.json") and digest(PREVIOUS/"freeze.json")==receipt["freeze_sha256"],
            "same source method and transcription")
    cases = [(int(r["mode"]),int(r["rpm"]),int(r["pitch_deg"]),Q(r["observed_Hz"]))
             for r in records("observations.csv") if r["observed_Hz"]]
    method = {"study":plan["study"],"files_sha256":{p:digest(HERE/p) for p in ("run.py","README.md","protocol.json")},
              "bound_owner_files_sha256":parent_files | {str(p.relative_to(OWNER)):digest(p) for p in (RECEIPT,TOOL)}}
    return plan,cases,method


def shown(r):
    rpm,pitch,f = r
    return {"rpm":rpm,"pitch_deg":pitch,"observed_Hz":str(f)}


def bounds(f,d,e,relative):
    return ((f-d)*(1-e),(f+d)*(1+e)) if relative else (f-d-e,f+d+e)


def solve(rows,d,relative):
    pairs = [(a,b) for a in rows for b in rows if a[0]<=b[0]]
    def need(pair):
        a,b = pair[0][2],pair[1][2]
        return (a-b-2*d)/(a+b if relative else 2)
    pair = max(pairs,key=need)
    e = max(Q(0),need(pair))
    prefix = []
    prev = Q(0)
    for speed, group in groupby(sorted(rows),key=lambda r:r[0]):
        window = [bounds(f,d,e,relative) for _,_,f in group]
        prev = max(prev,max(x[0] for x in window))
        require(all(prev<=x[1] for x in window),"attaining monotone fit on every reported speed")
        prefix.append([speed,str(prev)])
    return {"error_floor":str(e),"forcing_pair":[shown(r) for r in pair] if e else None,
            "speed_frequency_witness":prefix,"ordered_pairs":len(pairs)}


def explore(plan,cases,mark):
    outcomes = []
    for m in plan["modes"]:
        rows = [r[1:] for r in cases if r[0]==m]
        for token in plan["frequency_halfwidths_Hz"]:
            for metric in ("absolute_Hz","relative"):
                outcomes.append({"mode":m,"frequency_halfwidth_Hz":token,"metric":metric,
                                 **solve(rows,Q(token),metric=="relative")})
    return mark | {"comparisons":outcomes}


def audit(plan,cases,mark,saved):
    checks = 0
    require(all(saved[k]==v for k,v in mark.items()),"same source method")
    roster = [(m,d,method) for m in plan["modes"] for d in plan["frequency_halfwidths_Hz"] for method in ("absolute_Hz","relative")]
    for (mode,halfwidth,metric),probe in zip(roster,saved["comparisons"],strict=True):
        require((mode,halfwidth,metric)==(probe["mode"],probe["frequency_halfwidth_Hz"],probe["metric"]),"complete comparison roster")
        rows = [r[1:] for r in cases if r[0]==mode]
        e,d = map(Q,(probe["error_floor"],halfwidth))
        require(e>=0 and d>=0,"nonnegative error floor")
        fit = {x:Q(y) for x,y in probe["speed_frequency_witness"]}
        require(set(fit)=={rpm for rpm,_,_ in rows},"witness covers literal measurements")
        order = [fit[k] for k in sorted(fit)]
        require(all(a<=b for a,b in zip(order,order[1:])),"witness is nondecreasing")
        contrast = probe["forcing_pair"]
        if e:
            p,q = [(k["rpm"],k["pitch_deg"],Q(k["observed_Hz"])) for k in contrast]
            require(p in rows and q in rows and p[0]<=q[0],"observed ordered exclusion pair")
            lo,_ = bounds(p[2],d,e,metric=="relative")
            _,hi = bounds(q[2],d,e,metric=="relative")
            require(lo==hi,"the forcing pair needs the full reported allowance")
        else:
            require(contrast is None,"zero lower bound by nonnegativity")
        for rpm,_,f in rows:
            value = fit[rpm]
            gap = max((f-d-value)/(f-d),(value-f-d)/(f+d)) if metric=="relative" else abs(f-value)-d
            require(gap<=e,"direct fit check against the admitted reading interval")
            checks += 1
        n = len(rows)
        ties = sum(len(list(g))**2 for _,g in groupby(sorted(rows),key=lambda r:r[0]))
        require(probe["ordered_pairs"]==(n*n+ties)//2,"complete ordered-pair denominator")
    return {"status":"PASS","exact_certificates":len(roster),"observation_fit_checks":checks}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan,cases,method = bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh order-sensitivity certificate")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned pitch-order method")
    mark={"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,result=OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,mark)
    else:
        require(digest(result)==args.study_sha256 and load(first)==mark,"pinned first pitch-order outcome")
    if args.action=="audit":
        print(encode(audit(plan,cases,mark,load(result))|{"study_sha256":args.study_sha256}).decode(),end="")
        return
    computed=explore(plan,cases,mark)
    if args.action=="capture":
        claim(result,computed)
    else:
        require(result.read_bytes()==encode(computed),"byte-identical exact pitch-order replay")
    print(digest(result))


if __name__=="__main__":
    main()
