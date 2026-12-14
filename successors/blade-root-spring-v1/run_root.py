"""Freeze, capture and replay the rotating blade root-spring study."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import isqrt

from lineage import HERE, beam, claim, digest, encode, need, read, source, spin
from root_model import defect, forms, matrices, pair_margin, ritz, trial

METHOD = ("README.md", "protocol.json", "lineage.py", "root_model.py", "run_root.py",
          "audit_root.py", "tests/test_root.py")
MARKER = HERE / "results/first-attempt.json"
RESULT = HERE / "results/study.json"


def frozen(plan):
    return {"study": plan["study"], "before_first_root_spring": True,
            "files_sha256": {p: digest(HERE / p) for p in METHOD}}


def pinned(plan, pin):
    path = HERE / "freeze.json"
    need(digest(path) == pin and read(path) == frozen(plan), "frozen root spring method")


def marker(pin):
    return {"exclusive_first_capture": True, "freeze_sha256": pin}


def display(row, beta, speed2, pi, units, factor):
    lower = []
    for target in speed2:
        loss = defect(row, beta, target)
        lower.append(max(Q(0), ritz(row, target)-loss) if loss is not None else Q(0))
    lo = min(lower)*factor*units**2/(4*pi[1]**2)
    hi = ritz(row,speed2[-1])*factor*units**2/(4*pi[0]**2)
    floor = isqrt(lo.numerator//lo.denominator)
    ceiling = isqrt(hi.numerator//hi.denominator)
    return [floor, ceiling + (ceiling**2 < hi)]


def solve(plan, pin, bound):
    geometry, models, parent, steady = bound
    ei, length, density = (geometry[k] for k in ("flap_rigidity_N_m2","span_m","structural_line_density_kg_m"))
    factor = ei/(density*length**4)
    profiles = parent["profiles"]
    pairs = tuple(combinations(profiles,2))
    pi = list(map(Q,parent["pi_enclosure"]))
    scale = parent["display_units_per_hz"]
    need(scale == 1000000, "microhertz display units")
    spectral = spin.trial_library(parent["trial_library"])
    degree = parent["band_curvature_degree"]
    polys = beam.basis(degree)
    lineage = {r["rpm"][0]:r["profiles"] for r in steady["points"]
               if r["degree"] == degree and r["rpm"][0] == r["rpm"][1]}
    systems = {key: matrices(polys,v["cells"],spectral.multiply) for key,v in models.items()}
    need(plan["rpm_points"] == parent["point_rpm"] and
         plan["rpm_band_edges"][0] == parent["band_rpm_edges"][0] and
         plan["rpm_band_edges"][-1] == parent["band_rpm_edges"][-1], "inherited speed domain and anchors")
    results = []
    for alpha in map(Q,plan["root_stiffness_KL_over_EI"]):
        beta, base = {}, {}

        def at(name,k):
            angle, curvature = trial(parent,spectral,polys,systems[name],alpha,k)
            return {"theta":angle,"g":curvature} | forms(models[name]["cells"],angle,curvature,alpha,spectral.multiply)

        for key in profiles:
            stationary = at(key,Q(0))
            moments,_ = beam.power_moments(models[key]["cells"],3)
            trace = moments[3]/3 + moments[2]/alpha
            bound_two = trace - stationary["mass"]/stationary["elastic"]
            need(bound_two>0, "positive stationary second inverse upper bound")
            beta[key] = min(bound_two,moments[3]/3)
            base[key] = {"trial":stationary,"stationary_trace":trace,"second_inverse_upper":beta[key]}

        def evaluate(left,right):
            bounds = beam.k_interval(left,right,pi,factor)
            aim = sum(bounds)/2
            rows = base if aim == 0 else None
            trials = ({key:at(key,aim) for key in profiles} if rows is None else
                      {key:rows[key]["trial"] for key in profiles})
            compared = []
            for a,b in pairs:
                direct = pair_margin(trials[a],trials[b],beta[b],bounds)
                reverse = pair_margin(trials[b],trials[a],beta[a],bounds)
                slower = a if direct is not None and direct>0 else b if reverse is not None and reverse>0 else None
                compared.append({"profiles":[a,b],"slower":slower,"lower_gap_by_direction":[direct,reverse]})
            return {"rpm":[left,right],"trials":trials,"pair_orders":compared}, bounds

        points, bands = [], []
        for rpm in plan["rpm_points"]:
            record,bounds = evaluate(Q(rpm),Q(rpm))
            record["spring_frequency_microHz"] = {
                key:display(row,beta[key],bounds,pi,scale,factor) for key,row in record["trials"].items()}
            record["clamped_frequency_microHz"] = {key:lineage[rpm][key]["frequency_hz_display_units"] for key in profiles}
            points.append(record)

        def visit(left,right,depth):
            row,_ = evaluate(left,right)
            split = any(rec["slower"] is None for rec in row["pair_orders"]) and depth<plan["maximum_speed_refinement_depth"]
            bands.append(row | {"depth":depth,"split":split})
            if split:
                midpoint = (left+right)/2
                visit(left,midpoint,depth+1)
                visit(midpoint,right,depth+1)

        for a,b in pairwise(map(Q,plan["rpm_band_edges"])):
            visit(a,b,0)
        results.append({"alpha":alpha,"root_stiffness_N_m_per_rad":alpha*ei/length,"stationary":base,
                        "points":points,"bands":bands})
    return {"study":plan["study"],"freeze_sha256":pin,"geometry":geometry,"band_profiles":profiles,
            "frequency_units_per_hz":scale,"cases":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("freeze","capture","replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = read(HERE/"protocol.json")
    bound = source(plan)
    if args.action=="freeze":
        need(not MARKER.exists() and not RESULT.exists(), "version already attempted")
        claim(HERE/"freeze.json",frozen(plan))
        print(digest(HERE/"freeze.json"))
        return
    pin = args.freeze_sha256
    pinned(plan,pin)
    if args.action=="capture":
        MARKER.parent.mkdir(exist_ok=True)
        claim(MARKER,marker(pin))
        claim(RESULT,solve(plan,pin,bound))
    else:
        need(MARKER.read_bytes()==encode(marker(pin)),"exclusive root spring attempt")
        need(RESULT.read_bytes()==encode(solve(plan,pin,bound)),"byte-exact root spring study")
    print(digest(RESULT))


if __name__=="__main__":
    main()
