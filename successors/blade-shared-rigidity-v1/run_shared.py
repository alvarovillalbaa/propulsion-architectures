"""Prove first-flap ordering under a shared rigidity scale and differential scatter."""

import argparse
from fractions import Fraction as Q
from itertools import product
from math import lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
sys.path.insert(0, str(HERE.with_name("blade-compliant-rigidity-v1")))
import run_compliant as parent
from run_compliant import claim, digest, encode, need, read
from compliant import at_spring, trial_family

RECEIPT = OWNER / "docs/results/2026/11-27/blade-compliant-rigidity-verification.json"
METHOD = ("README.md", "protocol.json", "run_shared.py", "audit_shared.py", "tests/test_shared.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned compliant-rigidity receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / f) == h
         for f, h in receipt["files_sha256"].items()), "same five-spring evidence")
    *inputs, frozen = parent.bind()
    outcome_path = parent.OUT / "study.json"
    previous = parent.recorded(parent.admit(frozen, receipt["freeze_sha256"]), digest(outcome_path))
    need(plan["spring_alpha"] == inputs[0]["spring_alpha"] and plan["speed_range_rpm"] == [0,3000]
         and plan["common_rigidity_factor"] == ["9/10","11/10"], "registered common rigidity domain")
    scope = plan, inputs, previous
    method = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": digest(outcome_path), "files_sha256": {f: digest(HERE / f) for f in METHOD}}
    return scope, method


def corner_gap(slow, fast, slow_scale, fast_scale, a_min, k, beta):
    """Overbound the reference dual norm at a rectangle vertex."""
    low = slow_scale*parent.ritz(slow,k/slow_scale)
    high = fast_scale*parent.ritz(fast,k/fast_scale)
    mass = fast["mass"]
    denominator = mass*(1-beta*high)
    if denominator <= 0:
        return None
    norm = fast_scale**2/a_min*parent.beam.value(fast["numerator"],k/fast_scale)
    return high-low-norm/(mass**2*denominator)


def rectangle_gap(case, family, pair, corners, scales, reverse=False):
    amin,rmin,amax,rmax = corners
    if reverse:
        family, pair, scales = family[::-1], pair[::-1], scales[::-1]
    minimum = amin*scales[1]
    beta = case.beta(pair[1], minimum)/minimum
    speeds = case.speeds(rmin,rmax)
    values = []
    for common in dict.fromkeys((amin,amax)):
        a,b = (common*factor for factor in scales)
        rows = [at_spring(f, case.alpha/x) for f,x in zip(family,(a,b),strict=True)]
        values.extend(corner_gap(*rows,a,b,minimum,k,beta) for k in dict.fromkeys(speeds))
    return None if None in values else min(values)


def trial_fields(family):
    return [{"theta": f[0], "g": f[1]} for f in family]


def polynomial_product(left, right):
    left_scale=lcm(*(x.denominator for x in left))
    right_scale=lcm(*(x.denominator for x in right))
    a=[x.numerator*(left_scale//x.denominator) for x in left]
    b=[x.numerator*(right_scale//x.denominator) for x in right]
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                out[i+j]+=x*y
    return [Q(v,left_scale*right_scale) for v in out]


class LotCase:
    def __init__(self, plan, case):
        self.plan, self.case = plan, case
        self.low,self.high = map(Q,plan["common_rigidity_factor"])
        self.inherited = {}
        self.mid_trials = {}

    def family(self, group, name):
        key = (tuple(group["rpm"]),name)
        if key not in self.inherited:
            c = self.case
            self.inherited[key] = trial_family(c.models[name]["cells"],group["trials"][name],c.alpha,
                                                parent.forms,polynomial_product)
        return self.inherited[key]

    def one_trial(self,name,a,k):
        c=self.case
        t=c.alpha/a
        angle, g=parent.trial(c.steady,c.spectral,c.polys,c.operators[name],t,k/a)
        return {"theta":angle,"g":g}|parent.forms(c.models[name]["cells"],angle,g,t,polynomial_product)

    def fresh(self, pair, scales, a, rpm):
        c = self.case
        k = sum(c.speeds(rpm,rpm))/2
        return [trial_family(c.models[name]["cells"],self.one_trial(name,x*a,k),c.alpha/(x*a),
                             parent.forms,polynomial_product) for name,x in zip(pair,scales,strict=True)]

    def reversed_point(self, pair, scales, common, rpm):
        c = self.case
        speeds = c.speeds(rpm,rpm)
        center = sum(speeds)/2
        a,b = (s*common for s in scales)
        first = self.one_trial(pair[0],a,center)
        second = self.one_trial(pair[1],b,center)
        beta = c.beta(pair[0],a)/a
        gaps = [corner_gap(second,first,b,a,a,k,beta) for k in speeds]
        if None in gaps or min(gaps) <= 0:
            return None
        return {"pair":pair,"common":common,"rpm":rpm,"gap":min(gaps),
                "trials":[{key:trial[key] for key in ("theta","g")} for trial in (first,second)]}

    def point_reversal(self, units):
        e=Q(units,self.plan["fraction_scale"])
        scales=(1+e,1-e)
        point=next(group for group in self.case.case["points"] if Q(group["rpm"][0])==0)
        speed=Q(0)
        for pair in self.case.pairs:
            family=[self.family(point,name) for name in pair]
            for common in (self.high,self.low,Q(1)):
                vertex=(common,speed,common,speed)
                gap=rectangle_gap(self.case,family,pair,vertex,scales,reverse=True)
                if gap is not None and gap>0:
                    return {"pair":pair,"common":common,"rpm":speed,"gap":gap,"trials":trial_fields(family)}
                forward=rectangle_gap(self.case,family,pair,vertex,scales)
                if forward is None or forward<=0:
                    witness=self.reversed_point(pair,scales,common,speed)
                    if witness:
                        return witness
        return None

    def prove(self, units):
        e = Q(units,self.plan["fraction_scale"])
        scales = (1+e,1-e)
        cover = []
        for pair in self.case.pairs:
            def reversed_at(family, common, rpm):
                d = rectangle_gap(self.case,family,pair,(common,rpm,common,rpm),scales,reverse=True)
                if d is not None and d > 0:
                    return {"pair":pair,"common":common,"rpm":rpm,"gap":d,"trials":trial_fields(family)}
                return None

            for group in self.case.bands:
                left,right=map(Q,group["rpm"])
                pending=[(self.low,left,self.high,right,0)]
                while pending:
                    a,p,b,q,depth=pending.pop()
                    middle=(pair,(a+b)/2,(p+q)/2)
                    current=units
                    if depth==0:
                        family=[self.family(group,name) for name in pair]
                    else:
                        if middle not in self.mid_trials:
                            self.mid_trials[middle]=(units,self.fresh(pair,scales,*middle[1:]))
                        current,family=self.mid_trials[middle]
                    gap=rectangle_gap(self.case,family,pair,(a,p,b,q),scales)
                    if depth>=3 and current!=units and (gap is None or gap<=0):
                        family=self.fresh(pair,scales,*middle[1:])
                        self.mid_trials[middle]=(units,family)
                        gap=rectangle_gap(self.case,family,pair,(a,p,b,q),scales)
                    if gap is not None and gap > 0:
                        cover.append({"pair":pair,"common":[a,b],"rpm":[p,q],"gap":gap,"trials":trial_fields(family)})
                        continue
                    for t,r in product((a,b),(p,q)):
                        found=reversed_at(family,t,r)
                        if found:
                            return "reversed", found
                    if depth==self.plan["maximum_rectangle_depth"]:
                        return "unresolved", {"pair":pair,"common":[a,b],"rpm":[p,q],"gap":gap}
                    if (b-a)*(right-left) >= (q-p)*(self.high-self.low):
                        mid=(a+b)/2
                        pending.extend(((mid,p,b,q,depth+1),(a,p,mid,q,depth+1)))
                    else:
                        mid=(p+q)/2
                        pending.extend(((a,mid,b,q,depth+1),(a,p,b,mid,depth+1)))
        return "ordered",cover

    def calculate(self):
        hi=self.plan["max_tolerance_units"]
        witness=self.point_reversal(hi)
        need(witness is not None,"registered ceiling has a strict zero-speed reversal")
        tested={hi:"reversed"}
        low=0
        while hi-low>1:
            mid=(low+hi)//2
            probe=self.point_reversal(mid)
            if probe is None:
                low=mid
            else:
                hi,witness=mid,probe
                tested[hi]="reversed"
        offset=self.plan["first_cover_offset_units"]
        while True:
            lo=max(0,hi-offset)
            state,proof=self.prove(lo)
            tested[lo]=state
            if state=="ordered":
                break
            need(lo>0,"nominal common-factor cover")
            if state=="reversed":
                hi,witness=lo,proof
            offset*=2
        return {"alpha":self.case.alpha,"ordered_units":lo,"strict_reversal_units":hi,
                "search":[[n,status] for n,status in sorted(tested.items())],
                "ordered_cover":proof,"reversal_witness":witness}


def spring_cases(inputs):
    plan,geometry,models,steady,outcomes=inputs
    spectral=parent.spin.trial_library(steady["trial_library"])
    polys=parent.beam.basis(steady["band_curvature_degree"])
    operators={name:parent.matrices(polys,entry["cells"],polynomial_product) for name,entry in models.items()}
    return [parent.SpringCase(plan,geometry,models,steady,case,spectral,operators,polys) for case in outcomes["cases"]]


def evaluate(context, marker):
    plan,inputs,previous=context
    rows=[]
    for case,old in zip(spring_cases(inputs),previous["spring_cases"],strict=True):
        rows.append(LotCase(plan,case).calculate() | {"independent_only_ordered_units":old["ordered_units"],
                     "independent_only_fraction_scale":previous["fraction_scale"],
                     "root_stiffness_N_m_per_rad":old["root_stiffness_N_m_per_rad"]})
    return marker | {"fraction_scale":plan["fraction_scale"],"rows":rows}


def admit(method,pin):
    need(digest(FREEZE)==pin and read(FREEZE)==method,"externally pinned shared-rigidity method")
    return {"study":method["study"],"freeze_sha256":pin,"exclusive_first_capture":True}


def recorded(marker,pin):
    path=OUT/"study.json"
    need(read(OUT/"first-attempt.json")==marker and digest(path)==pin,"externally pinned shared-rigidity outcome")
    return read(path)


def arguments(actions=False):
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=not actions)
    cli.add_argument("--study-sha256",required=not actions)
    if actions:
        cli.add_argument("action",choices=("seal","capture","replay"))
    return cli.parse_args()


def main():
    args=arguments(actions=True)
    context,method=bind()
    if args.action=="seal":
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    marker=admit(method,args.freeze_sha256)
    if args.action=="capture":
        OUT.mkdir()
        claim(OUT/"first-attempt.json",marker)
        claim(OUT/"study.json",evaluate(context,marker))
    else:
        need(encode(recorded(marker,args.study_sha256))==encode(evaluate(context,marker)),
             "byte-identical shared-rigidity replay")
    print(digest(OUT/"study.json"))


if __name__=="__main__":
    main()
