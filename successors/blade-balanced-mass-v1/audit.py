"""Verify every primal, discrete dual and continuous integral independently."""

from fractions import Fraction as Q
from itertools import product
import json
from math import isqrt
import sys

from run import HERE, OWNER, SPANWISE, bind, digest, marker, need, read, verify


def simpson(fun,a,b):
    return (b-a)*(fun(a)+4*fun((a+b)/2)+fun(b))/6


def root_boxes(p):
    c,b,a = p
    if not a:
        return [] if not b else [(-c/b,-c/b)]
    delta = b*b-4*a*c
    if delta<0:
        return []
    scale = 1<<90
    radicand = delta*scale**2
    low = isqrt(radicand.numerator//radicand.denominator)
    high = low+int(low**2 != radicand)
    return [tuple(sorted(((-b+s*Q(low,scale))/(2*a),(-b+s*Q(high,scale))/(2*a)))) for s in (-1,1)]


def positive(p,early,late):
    a,b,c = p
    fun = lambda x: (c*x+b)*x+a
    boxes = [(max(x,early),min(y,late)) for x,y in root_boxes(p) if x<=late and y>=early]
    knots = sorted({early,late,*(s for box in boxes for s in box)})
    lower = upper = Q(0)
    for lo,hi in zip(knots,knots[1:]):
        mid = (lo+hi)/2
        if any(x<mid<y for x,y in boxes):
            points = [lo,hi]
            if c and lo<-b/(2*c)<hi:
                points.append(-b/(2*c))
            upper+=(hi-lo)*max(0,*(fun(s) for s in points))
        elif fun(mid)>0:
            exact = simpson(fun,lo,hi)
            lower+=exact
            upper+=exact
    return lower,upper


def audit_level(record,s,load,k):
    breaks = tuple(map(Q,record["breakpoints"]))
    density = tuple(map(Q,record["density_fraction_of_cap"]))
    need(breaks[0]==0 and breaks[-1]==1 and all(a<b for a,b in zip(breaks,breaks[1:])) and
         len(density)==len(breaks)-1 and all(0<=w<=1 for w in density),"admissible density profile")
    pieces = tuple(zip(breaks,breaks[1:]))
    for j in range(k):
        measured = sum(w*simpson(lambda x:x**j,a,b) for w,(a,b) in zip(density,pieces,strict=True))
        need(measured==Q(1,2*(j+1)),"exact moment conservation")
    reference = [simpson(load,max(s,a),b) if b>s else Q(0) for a,b in pieces]
    attained = sum(c*w for c,w in zip(reference,density,strict=True))
    need(attained==Q(record["attained"]),"primal load matches direct section integration")
    polynomial = tuple(map(Q,record["dual_polynomial"]))
    need(len(polynomial)==k,"dual uses exactly the registered moments")
    p0,p1,p2 = (*polynomial,*((Q(0),)*(3-k)))
    dual = lambda x: p0+p1*x+p2*x*x
    baseline = simpson(dual,Q(0),Q(1))/2
    bound = baseline+sum(max(0,c-simpson(dual,a,b)) for c,(a,b) in zip(reference,pieces,strict=True))
    need(bound==attained,"exact discrete dual equality")
    above = positive((load(Q(0))-p0,load(Q(1))-load(Q(0))-p1,-p2),s,Q(1))
    below = positive((-p0,-p1,-p2),Q(0),s)
    lo,hi = map(Q,record["continuous_dual_bound_enclosure"])
    need(lo<=baseline+above[0]+below[0]<=baseline+above[1]+below[1]<=hi,
         "independent discriminant enclosure confirms the continuous upper certificate")
    return attained,hi


def audit(plan,pin):
    verify(plan,pin)
    bind(plan)
    result = HERE/"results/study.json"
    data = read(result)
    need(data["freeze_sha256"]==pin and data["study"]==plan["study"] and
         read(HERE/"results/first-attempt.json")==marker(plan,pin),"checked first capture")
    spec = json.loads((OWNER/SPANWISE/"examples/beam.json").read_text(),parse_float=str)
    card, = spec["segments"]
    stock, = spec["materials"]
    root,tip,chord,depth = (Q(card[k]) for k in ("r_inner_m","r_outer_m","chord_m","thickness_m"))
    length = tip-root
    mass = length*Q(stock["density_kg_m3"])*chord*depth
    residue = Q(plan["uniform_nonstructural_mass_over_structural_mass"])*mass
    info = data["source"]
    need(Q(info["fixed_nonstructural_mass_kg"])==residue and Q(info["structural_mass_kg"])==mass and
         Q(info["uniform_centroid_radius_m"])==(root+tip)/2 and
         Q(info["uniform_total_polar_inertia_kg_m2"])==(mass+residue)*(tip**3-root**3)/(3*length),
         "SI geometry, mass, balance and polar inertia")
    axes = ("centrifugal_per_omega_squared","mass_proportional_moment_per_acceleration")
    keys = set(product(map(Q,plan["stations_normalized_span"]),axes,plan["moment_arms"]))
    levels_checked = invariant = 0
    for row in data["rows"]:
        s,axis,arm = Q(row["station"]),row["coefficient"],row["constraints"]
        keys.remove((s,axis,arm))
        cut = root+length*s
        effect = lambda r: r if axis==axes[0] else r-cut
        load = lambda x: effect(root+length*x)/length
        structural = mass/length*simpson(effect,cut,tip)
        uniform = (mass+residue)/length*simpson(effect,cut,tip)
        need(Q(row["uniform_kg_m"])==uniform,"direct SI reference")
        if s in (0,1):
            need(not row["levels"],"analytic root or tip")
            maximum = minimum = [uniform,uniform]
            invariant+=1
        else:
            k = plan["moment_arms"][arm]
            values = [audit_level(level,s,load,k) for level in row["levels"]]
            need(1<=len(values)<=1+plan["maximum_adaptations"],"registered numerical effort")
            attained = max(u for u,_ in values)
            bounded = min(structural/(mass*length),*(v for _,v in values))
            maximum = [structural+2*residue*length*x for x in (attained,bounded)]
            minimum = [2*uniform-w for w in reversed(maximum)]
            need(Q(row["attainable_increase_fraction"])==maximum[0]/uniform-1 and
                 Q(row["possible_increase_upper_fraction"])==maximum[1]/uniform-1,
                 "relative SI endpoint projections")
            levels_checked+=len(values)
        need(list(map(Q,row["maximum_enclosure_kg_m"]))==maximum and
             list(map(Q,row["minimum_enclosure_kg_m"]))==minimum,"complete claim bounds")
    need(not keys,"registered stations and arms")
    return {"status":"PASS","exact_discrete_dual_and_continuous_checks":levels_checked,
            "root_or_tip_invariances":invariant,"study_sha256":digest(result)}


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python -B audit.py <freeze-sha256>")
    print(json.dumps(audit(read(HERE/"protocol.json"),sys.argv[1])))
