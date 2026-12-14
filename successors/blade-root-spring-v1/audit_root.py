"""Independently reconstruct rotating root-spring certificates on local spans."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, zip_longest

from lineage import HERE, digest, encode, need, pi_control, read, source, translate
from run_root import MARKER, RESULT, marker, pinned


def inner(a,b,weights):
    return sum(x*y*weights[i+j] for i,x in enumerate(a) for j,y in enumerate(b) if x and y)


def convolution(a,b):
    out = [Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                out[i+j] += x*y
    return out


def local(cells,eta,angle,g,alpha):
    slope=[angle,*(v/i for i,v in enumerate(g,1))]
    displacement=[Q(0),*(v/i for i,v in enumerate(slope,1))]
    tension_at_end = force_at_end = moment_at_end = geo_at_end = Q(0)
    p, b, z = alpha*angle**2, Q(0), Q(0)
    root_mass = root_geo = Q(0)
    slabs=[]
    for lo,hi,m,_ in reversed(cells):
        span=hi-lo
        weights=[span**j/j for j in range(1,2*len(g)+8)]
        d,v,h=(translate(row,hi) for row in (displacement,slope,g))
        tension=[tension_at_end,m*(eta+hi),-m/2]
        mom=[moment_at_end,force_at_end,*(m*d[j]/((j+1)*(j+2)) for j in range(len(d)))]
        axial=[geo_at_end,*(v/(j+1) for j,v in enumerate(convolution(tension,v)))]
        p+=inner(h,h,weights)
        b+=m*inner(d,d,weights)
        z+=inner(convolution(tension,v),v,weights)
        root_mass+=m*inner(d,[hi,Q(-1)],weights)
        root_geo+=inner(tension,v,weights)
        force_at_end=sum(j*c*span**(j-1) for j,c in enumerate(mom) if j)
        tension_at_end,moment_at_end,geo_at_end=(sum(v*span**j for j,v in enumerate(row))
                                               for row in (tension,mom,axial))
        slabs.append((h,mom,axial,weights))
    need(moment_at_end==root_mass and geo_at_end==root_geo,"independent spring coordinate force")
    base=p*root_mass-b*alpha*angle
    step=z*root_mass-b*root_geo
    gram=[base**2/alpha,2*base*step/alpha,step**2/alpha]
    for g_local,f,c,w in slabs:
        a=[p*x-b*y for x,y in zip_longest(f,g_local,fillvalue=Q(0))]
        d=[z*x-b*y for x,y in zip_longest(f,c,fillvalue=Q(0))]
        gram[0]+=inner(a,a,w)
        gram[1]+=2*inner(a,d,w)
        gram[2]+=inner(d,d,w)
    need(p>0 and b>0 and z>=0 and gram[0]>=0 and gram[2]>=0 and gram[1]**2<=4*gram[0]*gram[2],
         "nonnegative quadratic residual form")
    return p,b,z,gram


def compare_saved(row,model,eta,alpha,degree,stats):
    angle=Q(row["theta"])
    g=list(map(Q,row["g"]))
    need(len(g)==degree+1,"complete curvature trial")
    p,b,z,q=local(model["cells"],eta,angle,g,alpha)
    need([p,b,z]==[Q(row[x]) for x in ("elastic","mass","geometric")] and q==list(map(Q,row["numerator"])),
         "exact local spring trial and residual")
    stats["reconstructed_continuum_trials"]+=1
    return p,b,z,q


def endpoint(row,beta,k):
    p,b,z,c=row
    a=p+k*z
    gap=b-beta*a
    upper=a/b
    if gap<=0:
        return upper,None
    q=sum(e*k**j for j,e in enumerate(c))
    return upper,upper-q/(b*b*gap)


def check_panel(record,trials,alpha,models,eta,degree,stats,beta,pi,factor,expected):
    l,r=map(Q,record["rpm"])
    need((l,r)==expected and set(record["trials"])==set(trials),"registered speed and trial roles")
    kk=((pi[0]*l/30)**2/factor,(pi[1]*r/30)**2/factor)
    marks={}
    for name,row in record["trials"].items():
        data=compare_saved(row,models[name],eta,alpha,degree,stats)
        marks[name]=[endpoint(data,beta[name],k) for k in kk]
    need([v["profiles"] for v in record["pair_orders"]]==[list(pair) for pair in combinations(trials,2)],
         "all pairwise order constraints")
    for row in record["pair_orders"]:
        a,b=row["profiles"]
        lowers=[]
        for slow,fast in ((a,b),(b,a)):
            d=[f[1]-s[0] if f[1] is not None else None for f,s in zip(marks[fast],marks[slow],strict=True)]
            lowers.append(None if None in d else min(d))
        stored=[Q(v) if v is not None else None for v in row["lower_gap_by_direction"]]
        need(stored==lowers and row["slower"]==next((name for d,name in zip(lowers,(a,b),strict=True)
             if d is not None and d>0),None),"directed entire-band Temple margins")
        stats["verified_pair_orders"]+=1
    return marks


def audit(plan,pin,report,bound):
    geo,models,parent,saved=bound
    names=parent["profiles"];degree=parent["band_curvature_degree"]
    length, ei, mu = (geo[k] for k in ("span_m","flap_rigidity_N_m2","structural_line_density_kg_m"))
    eta=geo["root_m"]/length
    factor=ei/(mu*length**4)
    pi=list(map(Q,parent["pi_enclosure"]))
    pi_control(pi)
    units=parent["display_units_per_hz"]
    need(report["study"]==plan["study"] and report["freeze_sha256"]==pin and
         report["band_profiles"]==names and report["frequency_units_per_hz"]==units and
         {k:Q(v) for k,v in report["geometry"].items()}==geo,"study and inherited geometry")
    inherited={Q(r["rpm"][0]):r["profiles"] for r in saved["points"] if r["degree"]==degree}
    stats=Counter()
    for token,group in zip(plan["root_stiffness_KL_over_EI"],report["cases"],strict=True):
        alpha=Q(token)
        need(Q(group["alpha"])==alpha and Q(group["root_stiffness_N_m_per_rad"])==alpha*ei/length and
             set(group["stationary"])==set(names),"root stiffness units and profile roster")
        beta={}
        for name,row in group["stationary"].items():
            model=models[name]
            p,b,_,_=compare_saved(row["trial"],model,eta,alpha,degree,stats)
            tr_clamp=sum(m*(v**4-u**4)/12 for u,v,m,_ in model["cells"])
            tr_root=sum(m*(v**3-u**3)/(3*alpha) for u,v,m,_ in model["cells"])
            trace=tr_clamp+tr_root
            beta[name]=min(tr_clamp,trace-b/p)
            need(Q(row["stationary_trace"])==trace and Q(row["second_inverse_upper"])==beta[name]>0,
                 "traced second inverse eigenvalue ceiling")
        for rpm,row in zip(map(Q,plan["rpm_points"]),group["points"],strict=True):
            values=check_panel(row,names,alpha,models,eta,degree,stats,beta,pi,factor,(rpm,rpm))
            need(set(row["spring_frequency_microHz"])==set(names) and
                 row["clamped_frequency_microHz"]=={m:inherited[rpm][m]["frequency_hz_display_units"] for m in names},
                 "inherited clamped comparators")
            for name,(lo,hi) in row["spring_frequency_microHz"].items():
                worst=min(max(Q(0),lower) if lower is not None else Q(0) for _,lower in values[name])
                best=max(upper for upper,_ in values[name])
                low2=worst*factor*units**2/(4*pi[1]**2)
                high2=best*factor*units**2/(4*pi[0]**2)
                need(lo**2<=low2<(lo+1)**2 and (hi-1)**2<high2<=hi**2,"exact outward microhertz endpoints")
                stats["point_frequency_ranges"]+=1
        bands=iter(group["bands"])

        def cover(a,b,depth):
            row=next(bands)
            check_panel(row,names,alpha,models,eta,degree,stats,beta,pi,factor,(a,b))
            uncertain=any(r["slower"] is None for r in row["pair_orders"])
            split=uncertain and depth<plan["maximum_speed_refinement_depth"]
            need(row["depth"]==depth and row["split"] is split,"complete registered refinement tree")
            if split:
                mid=(a+b)/2
                cover(a,mid,depth+1)
                cover(mid,b,depth+1)
            else:
                stats["closed_speed_bands"]+=1
                stats["unresolved_terminal_bands"]+=uncertain
                stats["terminal_reverse_pairs"]+=sum(r["slower"]==r["profiles"][1] for r in row["pair_orders"])
        for a,b in pairwise(map(Q,plan["rpm_band_edges"])):
            cover(a,b,0)
        need(next(bands,None) is None,"no unregistered speed bands")
    return {"status":"PASS","counts":stats}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    args=cli.parse_args()
    plan=read(HERE/"protocol.json")
    pin=args.freeze_sha256
    pinned(plan,pin)
    need(digest(RESULT)==args.study_sha256 and MARKER.read_bytes()==encode(marker(pin)),
         "study and marker pins")
    record=audit(plan,pin,read(RESULT),source(plan))
    print(encode(record|{"study_sha256":args.study_sha256}).decode(),end="")


if __name__=="__main__":
    main()
