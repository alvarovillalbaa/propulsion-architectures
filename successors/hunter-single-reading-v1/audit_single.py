"""Audit literal speed knots, robust exclusions and fixed-placement corrections."""

from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import chain

from audit_speed_window import check_dual
from run_single import joint, load, require


def physical(witness, measured, omitted, q, delta, width, counts):
    speeds = sorted({s for _,s,_ in measured})
    values = {row[0]:tuple(map(Q,row[1:])) for row in witness}
    require(list(values)==speeds and len(values)==len(witness),"all native knots retained")
    for speed,(used,a,b) in values.items():
        require(abs(used-speed)<=width and 0<used and 0<=a<=b,"ordered positive speed and nonnegative ordered modes")
    for a,b,c in zip(speeds,speeds[1:],speeds[2:]):
        x,y,z = [values[s][0]**2 for s in (a,b,c)]
        require(x<y<z,"literal speed order")
        for end in (2,3):
            u,v,w = (sum(values[s][1:end]) for s in (a,b,c))
            require((v-u)/(y-x)>=(w-v)/(z-y),"independent curvature of first mode and trace")
            counts["shape_secants"] += 1
    for row in measured:
        if row!=omitted:
            rank,s,f = row
            require(q*(f-delta)**2<=values[s][rank]<=(f+delta)**2,"remaining literal frequency window")
            counts["native_readings_checked"] += 1
    return speeds,values


def translate_literal(rows, omitted, delta, speeds, anchor):
    n = len(speeds)
    zeros = dict.fromkeys(range(2*n),Q(0))
    index = {s:i for i,s in enumerate(speeds)}
    for s,i in index.items():
        chosen = anchor[s][0]
        yield f"order_{chosen}", {i:Q(1),i+n:Q(-1)}, Q(0)
    for a,b,c in zip(speeds,speeds[1:],speeds[2:]):
        x,y,z = (anchor[s][0]**2 for s in (a,b,c))
        coeff = {index[a]:z-y,index[b]:x-z,index[c]:y-x}
        speed = anchor[b][0]
        yield f"first_{speed}", coeff, Q(0)
        yield f"trace_{speed}", coeff | {i+n:v for i,v in coeff.items()},Q(0)
    for rank,s,f in rows:
        if (rank,s,f)!=omitted:
            i = (rank-1)*n+index[s]
            chose = anchor[s][0]
            yield f"lower_{rank}_{chose}", {i:Q(-1)}, -(f-delta)**2
            yield f"upper_{rank}_{chose}", {i:Q(1)}, (f+delta)**2
    for i in zeros:
        yield f"nonnegative_{i}", {i:Q(-1)}, Q(0)


def correction(card, rows, omitted, delta, width, counts):
    saved = card["correction"]
    speeds, amended = physical(saved["witness"], rows, omitted,Q(1),delta,width,counts)
    rank,s,f = omitted
    squared = amended[s][rank]
    lo,hi = (f-delta)**2,(f+delta)**2
    nanos = saved["absolute_extra_nHz"]
    if saved["direction"]=="none":
        require(lo<=squared<=hi and nanos==[0,0],"original interval needs no adjustment")
        counts["unaltered_omissions"] += 1
        return
    _,anchor = physical(saved["starting_witness"],rows,omitted,Q(1),delta,width,counts)
    require([amended[s][0] for s in speeds]==[anchor[s][0] for s in speeds],"same speed placement for correction LP")
    if saved["direction"]=="up":
        require(squared>hi,"reading must rise at this placement")
        direction = Q(-1)
        low_hz,high_hz = (f+delta+Q(n,10**9) for n in nanos)
    else:
        require(saved["direction"]=="down" and squared<lo,"reading must fall at this placement")
        direction = Q(1)
        low_hz,high_hz = (f-delta-Q(n,10**9) for n in reversed(nanos))
    require(0<=low_hz<=high_hz and low_hz**2<=squared<=high_hz**2
            and nanos[0]>=0 and 0<=nanos[1]-nanos[0]<=1,"directed square-root correction bounds")
    step = Q(saved["squared_objective_step"])
    require(step==direction*(squared-anchor[s][rank]) and step>=0,"attained correction objective")
    n = len(speeds)
    j = (rank-1)*n+speeds.index(s)
    baseline = [anchor[rpm][k] for k,rpm in ((k,rpm) for k in (1,2) for rpm in speeds)]
    facts = {name:(entries, bound-sum(baseline[i]*c for i,c in entries.items()))
             for name,entries,bound in translate_literal(rows,omitted,delta,speeds,anchor)}
    val, price_sum = Counter(), Q(0)
    objective = Q(0)
    for name,q in saved["dual"].items():
        price = Q(q)
        require(price>0,"positive dual multiplier")
        if name=="objective":
            objective += price
            val[j] -= direction*price
        else:
            coeff,bound = facts[name]
            require(bound>=0,"translated nonnegative slack")
            price_sum += price*bound
            for i,c in coeff.items():
                val[i] += price*c
    require(objective>=1 and not any(val.values()) and price_sum==step,
            "independent dual upper bound equals displacement witness")
    counts["correction_duals_checked"] += 1


def audit(plan, measured, inherited, saved, marker):
    require(all(saved[k]==v for k,v in marker.items()),"same pinned omission study")
    literal = {p:[] for p in (0,20,40)}
    stationary = 0
    with (joint.SOURCE/"observations.csv").open(newline="") as stream:
        header,*rows = csv.reader(stream,strict=True)
        require(header==["pitch_deg","mode","rpm","observed_Hz","hunter_Hz"],"literal archive fields")
        for p,m,rpm,hz,_ in rows:
            if hz:
                literal[int(p)].append((int(m),int(rpm),Q(hz)))
            else:
                require(not p and rpm=="0","calculated-only control preserved")
                stationary += 1
    require(measured==literal and stationary==2,"all native observations and two historical controls")
    delta,width = map(Q,(plan["frequency_halfwidth_Hz"],plan["independent_speed_halfwidth_rpm"]))
    first = load(joint.PRIOR/"results/study.json")["reading_window_comparisons"]
    prior20, = [r for r in first if r["pitch_deg"]==20 and Q(r["frequency_halfwidth_Hz"])==delta and Q(r["speed_halfwidth_rpm"])==width]
    require(Q(prior20["normalized_ratio_squared"])<1,"verified first mode alone excludes pitch 20")
    counts = Counter()
    roster = [(pitch,row) for pitch in sorted(literal) for row in literal[pitch]]
    for (pitch,omitted),card in zip(roster,saved["results"],strict=True):
        require((card["pitch_deg"],(card["mode"],card["rpm"],Q(card["observed_Hz"])))==(pitch,omitted),
                "every native omission accounted for")
        if card.get("certificate")=="inherited_first_mode_only":
            require(pitch==20 and omitted[0]==2 and card["status"]=="excluded","preserved first-mode rows exclude")
        elif "relaxation" in card:
            kept = [row for row in literal[pitch] if row!=omitted]
            seed = Q(card["relaxation_seed"])
            require(0<seed<=1,"exclusion considered at admissible q=1")
            check_dual(card["relaxation"],kept,delta,width,seed,counts)
            require((Q(card["relaxation"]["q"])<1)==(card["status"]=="excluded"),
                    "strict verified exclusion throughout speed windows")
        if card["status"]=="compatible":
            require(Q(card["attained_q"])==1,"verified all retained intervals at unit normalization")
            correction(card,literal[pitch],omitted,delta,width,counts)
        elif card["status"]=="unresolved":
            q = Q(card["attained_q"])
            require(0<q<1,"unresolved candidate not promoted")
            physical(card["best_witness"],literal[pitch],omitted,q,delta,width,counts)
        else:
            require(card["certificate"] in {"independent_speed_relaxation","inherited_first_mode_only"},"proved exclusion")
        counts["omissions_checked"] += 1
    summaries = {str(p):dict(Counter(card["status"] for card in saved["results"] if card["pitch_deg"]==p)) for p in literal}
    require(counts["omissions_checked"]==23 and summaries==saved["summary"],"complete omission scorecard")
    return {"status":"PASS",**counts}
