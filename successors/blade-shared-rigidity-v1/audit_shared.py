"""Reintegrate the decisive forms and verify the full common rigidity cover."""

from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise, zip_longest
from math import lcm

from run_shared import admit, arguments, bind, encode, need, recorded
from audit_compliant import pi_control
from audit_root import convolution, translate


def integers(values):
    denominator=lcm(*(v.denominator for v in values))
    return [v.numerator*(denominator//v.denominator) for v in values],denominator


def weighted_inner(left,right,integrals):
    a,an=integers(left)
    b,bn=integers(right)
    w,wn=integers(integrals[:len(left)+len(right)-1])
    return Q(sum(x*y*w[i+j] for i,x in enumerate(a) for j,y in enumerate(b) if x and y),an*bn*wn)


def local(cells,eta,angle,g,alpha):
    slope=[angle,*(v/i for i,v in enumerate(g,1))]
    displacement=[Q(0),*(v/i for i,v in enumerate(slope,1))]
    tension_at_tip=force_at_tip=moment_at_tip=axial_at_tip=Q(0)
    bending, mass, geometric=alpha*angle**2,Q(0),Q(0)
    root_mass=root_geo=Q(0)
    slabs=[]
    for a,b,density,_ in reversed(cells):
        span=b-a
        weights=[span**j/j for j in range(1,2*len(g)+8)]
        d,v,h=(translate(row,b) for row in (displacement,slope,g))
        tension=[tension_at_tip,density*(eta+b),-density/2]
        moment=[moment_at_tip,force_at_tip,*(density*x/((j+1)*(j+2)) for j,x in enumerate(d))]
        load=convolution(tension,v)
        axial=[axial_at_tip,*(x/(j+1) for j,x in enumerate(load))]
        bending+=weighted_inner(h,h,weights)
        mass+=density*weighted_inner(d,d,weights)
        geometric+=weighted_inner(load,v,weights)
        root_mass+=density*weighted_inner(d,[b,Q(-1)],weights)
        root_geo+=weighted_inner(tension,v,weights)
        force_at_tip=sum(j*x*span**(j-1) for j,x in enumerate(moment) if j)
        tension_at_tip,moment_at_tip,axial_at_tip=(sum(x*span**j for j,x in enumerate(row))
                                                for row in (tension,moment,axial))
        slabs.append((h,moment,axial,weights))
    need(moment_at_tip==root_mass and axial_at_tip==root_geo,"independent root integrals")
    zero=bending*root_mass-mass*alpha*angle
    step=geometric*root_mass-mass*root_geo
    gram=[zero**2/alpha,2*zero*step/alpha,step**2/alpha]
    for h,moment,axial,w in slabs:
        v0=[bending*x-mass*y for x,y in zip_longest(moment,h,fillvalue=Q(0))]
        v1=[geometric*x-mass*y for x,y in zip_longest(moment,axial,fillvalue=Q(0))]
        gram[0]+=weighted_inner(v0,v0,w)
        gram[1]+=2*weighted_inner(v0,v1,w)
        gram[2]+=weighted_inner(v1,v1,w)
    return bending,mass,geometric,gram


def second_bound(cells,eta,trial,alpha):
    p,mass,_,_=local(cells,eta,Q(trial["theta"]),list(map(Q,trial["g"])),alpha)
    clamped=sum(m*(b**4-a**4)/12 for a,b,m,_ in cells)
    root=sum(m*(b**3-a**3)/(3*alpha) for a,b,m,_ in cells)
    result=min(clamped,clamped+root-mass/p)
    need(result>0,"positive second inverse bound")
    return result


def check_region(trials, pair, lot, rpm, scales, alpha, eta, factor, pi, models, stationary, counts):
    b_ref=lot[0]*scales[1]
    beta=second_bound(models[pair[1]]["cells"],eta,stationary[pair[1]]["trial"],alpha/b_ref)/b_ref
    frequencies=[]
    for common in sorted(set(lot)):
        a,b=[common*d for d in scales]
        rows=[]
        for name,trial,modulus in zip(pair,trials,(a,b),strict=True):
            rows.append(local(models[name]["cells"],eta,Q(trial["theta"]),[Q(g) for g in trial["g"]],
                              alpha/modulus))
            counts["local_reintegrations"]+=1
        k_values=[(x*y/30)**2/factor for x,y in zip(pi,rpm,strict=True)]
        for k in sorted(set(k_values)):
            p0,m0,z0,_=rows[0]
            p1,m1,z1,g1=rows[1]
            r0=(a*p0+k*z0)/m0
            r1=(b*p1+k*z1)/m1
            need(1-beta*r1>0,"positive reference spectral denominator")
            error=sum(weight*(k/b)**n for n,weight in enumerate(g1))
            error*=b**2/(b_ref*m1**3*(1-beta*r1))
            frequencies.append(r1-r0-error)
            counts["corners_verified"]+=1
    return min(frequencies)


def check_cover(rects, lot, rpm):
    """Verify every open lot strip is tiled once in the speed direction."""
    edges=sorted({v for (l,h),_ in rects for v in (l,h)})
    need(edges and edges[0]==lot[0] and edges[-1]==lot[1],"complete common rigidity endpoints")
    for left,right in pairwise(edges):
        mid=(left+right)/2
        speeds=sorted(y for (l,h),y in rects if l<mid<h)
        cursor=rpm[0]
        for start,stop in speeds:
            need(cursor==start<stop<=rpm[1],"no missing or overlapping speed bands")
            cursor=stop
        need(cursor==rpm[1],"full common-speed domain")


def audit(context,marker,result):
    plan,(_,geometry,models,steady,root),prior=context
    length=geometry["span_m"]
    eta=geometry["root_m"]/length
    rigidity=geometry["flap_rigidity_N_m2"]
    factor=rigidity/(geometry["structural_line_density_kg_m"]*length**4)
    pi=list(map(Q,steady["pi_enclosure"]))
    pi_control(pi)
    lot=list(map(Q,plan["common_rigidity_factor"]))
    rpm=list(map(Q,plan["speed_range_rpm"]))
    pairs=tuple(pairwise(steady["profiles"]))
    scale=plan["fraction_scale"]
    counts=Counter()
    need(all(result[k]==v for k,v in marker.items()) and result["fraction_scale"]==scale,
         "same frozen study and units")
    for row,control,inherited in zip(result["rows"],root["cases"],prior["spring_cases"],strict=True):
        alpha=Q(control["alpha"])
        need(Q(row["alpha"])==alpha and Q(row["root_stiffness_N_m_per_rad"])==alpha*rigidity/length,
             "same physical spring")
        need(row["independent_only_ordered_units"]==inherited["ordered_units"]
             and row["independent_only_fraction_scale"]==prior["fraction_scale"],"unchanged independent-only control")
        records=dict(row["search"])
        need(len(records)==len(row["search"])
             and all(type(n) is int and 0<=n<=plan["max_tolerance_units"]
                     and s in ("ordered","reversed","unresolved") for n,s in records.items()),"valid search record")
        good,bad=row["ordered_units"],row["strict_reversal_units"]
        need(good==max(n for n,v in records.items() if v=="ordered")
             and bad==min((n for n,v in records.items() if v=="reversed"),default=None)
             and (bad is None or good<bad),"proved bracket endpoints")

        def region(item,shared,speed,units,reverse=False):
            pair=tuple(item["pair"])
            need(pair in pairs and len(item["trials"])==2 and
                 all(len(x["g"])==steady["band_curvature_degree"]+1 for x in item["trials"]),
                 "registered pair and complete trials")
            e=Q(units,scale)
            multipliers=(1+e,1-e)
            trials=item["trials"]
            if reverse:
                trials,pair,multipliers=trials[::-1],pair[::-1],multipliers[::-1]
            gap=check_region(trials,pair,shared,speed,multipliers,alpha,eta,factor,pi,models,control["stationary"],counts)
            need(gap==Q(item["gap"])>0,"strict independently reconstructed gap")

        cover=row["ordered_cover"]
        need({tuple(r["pair"]) for r in cover}==set(pairs),"all adjacent comparisons")
        for pair in pairs:
            certified=[]
            for tile in (x for x in cover if tuple(x["pair"])==pair):
                a,b=map(Q,tile["common"])
                p,q=map(Q,tile["rpm"])
                need(lot[0]<=a<b<=lot[1] and rpm[0]<=p<q<=rpm[1],"tile inside common lot and speed domain")
                region(tile,[a,b],[p,q],good)
                certified.append(((a,b),(p,q)))
                counts["rectangles_verified"]+=1
            check_cover(certified,lot,rpm)
        reverse=row["reversal_witness"]
        if bad is None:
            need(reverse is None,"no unproved reversal")
        else:
            a,p=Q(reverse["common"]),Q(reverse["rpm"])
            need(lot[0]<=a<=lot[1] and rpm[0]<=p<=rpm[1],"admissible strict reversal")
            region(reverse,[a,a],[p,p],bad,reverse=True)
            counts["reversals_verified"]+=1
        counts["springs"]+=1
    return {"status":"PASS","study":marker["study"],"counts":dict(counts)}


if __name__=="__main__":
    args=arguments()
    context,method=bind()
    marker=admit(method,args.freeze_sha256)
    result=recorded(marker,args.study_sha256)
    print(encode(audit(context,marker,result)|{"freeze_sha256":args.freeze_sha256,
                "study_sha256":args.study_sha256}).decode(),end="")
