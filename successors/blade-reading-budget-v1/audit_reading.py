"""Reintegrate modal forms and verify all fixed-blade and middle-box bounds."""

from collections import Counter
from fractions import Fraction as Q

from audit_resolved import mode_bounds
from audit_shared import check_cover, pi_control
from run_mismatch import need, square_root


def audit(plan,settings,bound,roles,previous,result,marker):
    base,(_,geometry,models,steady,roots),_ = bound
    eta = geometry["root_m"]/geometry["span_m"]
    factor = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    pi = tuple(map(Q,steady["pi_enclosure"]))
    pi_control(pi)
    grid = 1 << settings["square_root_fraction_bits"]
    scale = square_root(factor,grid)
    names = steady["profiles"]
    ppm = base["fraction_scale"]
    gamma = Q(settings["gain_error_fraction"])
    nmin,nmax = map(Q,settings["speed_domain_rpm"])
    tol = Q(plan["target_error_width_Hz"])
    need(all(result[k]==v for k,v in marker.items()) and result["profiles"]==names==previous["profiles"],
         "same measured comparison conventions and model cases")
    counts = Counter()
    for (index,material),prior,row in zip(roles,previous["roles"],result["roles"],strict=True):
        joint = roots["cases"][index]
        alpha = Q(joint["alpha"])
        need((row["spring_index"],row["material_ppm"])==(index,material)
             and set(row["arms"])==set(settings["gain_modes"]),"same full spring and gain roster")
        for mode,probes in row["arms"].items():
            earlier = prior["arms"][mode]
            lot,nominal = map(Q,earlier["upper_witness"]["point"])
            allowance = Q(earlier["attainable_at_ppm"],ppm)
            a,b = 1-gamma,1-gamma if mode=="shared" else 1+gamma

            def f(record,profile,s,t,n):
                name = names[profile]
                trial = record["trial"]
                need(len(trial["g"])==steady["band_curvature_degree"]+1,"same mode trial degree")
                rigidity = lot*(1+Q(material,ppm)*(2*s-1))
                stiffness = alpha*(1+allowance*(2*t-1))
                k = tuple((n*p/30)**2/factor for p in pi)
                low,high = mode_bounds(models[name],joint["stationary"][name],trial,stiffness,rigidity,k,eta,counts)
                lo = square_root(low,grid)[0]*scale[0]/(2*pi[1])
                hi = square_root(high,grid)[1]*scale[1]/(2*pi[0])
                need(lo<=hi and tuple(map(Q,record["Hz"]))==(lo,hi),"same integrated frequency enclosure")
                return lo,hi

            for width,value in zip(plan["widths_millirpm"],probes,strict=True):
                half = Q(width,1000)
                slow,fast = max(nmin,nominal-half),min(nmax,nominal+half)
                need(value["width_millirpm"]==width and list(map(Q,value["speeds_rpm"]))==[slow,fast],
                     "same clipped independent speed endpoints")
                out = f(value["outboard"],0,Q(1),Q(1),slow)
                comp = f(value["complement"],2,Q(0),Q(0),fast)
                witness = value["witness"]
                s,t = map(Q,witness["middle"])
                need(0<=s<=1 and 0<=t<=1,"one fixed admitted middle")
                x = f(witness["at_low_speed"],1,s,t,slow)
                y = f(witness["at_high_speed"],1,s,t,fast)
                gaps = a*out[0]-b*y[1],a*x[0]-b*comp[1]
                need(tuple(map(Q,witness["gap_lower_Hz"]))==gaps,"same attainable gaps")
                low = min(gaps)/2
                need(1<=len(value["tiles"])<=plan["maximum_middle_splits"]+1,"bounded complete tile cover")
                rects,checks = [],[]
                for tile in value["tiles"]:
                    s0,t0,s1,t1 = map(Q,tile["box"])
                    need(0<=s0<s1<=1 and 0<=t0<t1<=1,"admitted middle box")
                    soft = f(tile["fast_soft"],1,s0,t0,fast)[0]
                    stiff = f(tile["slow_stiff"],1,s1,t1,slow)[1]
                    first,second = a*out[1]-b*soft,a*stiff-b*comp[0]
                    # The weighted sum cannot exceed its value for zero rise,
                    # or the sum of the separately bounded gaps.
                    combined = min(a*first+b*second,a*a*out[1]-b*b*comp[0])/(a+b)
                    upper = min(first,second,combined)/2
                    need(Q(tile["error_upper_Hz"])==upper,"same valid upper bound on the box")
                    rects.append(((s0,s1),(t0,t1)))
                    checks.append(upper)
                check_cover(rects,(Q(0),Q(1)),(Q(0),Q(1)))
                high = max(checks)
                status = "excluded" if high<=0 else "attainable" if low>0 else "unresolved"
                need(low<=high and list(map(Q,value["signed_error_halfwidth_Hz"]))==[low,high]
                     and value["target_met"]==(high-low<=tol) and value["zero_additive_status"]==status,
                     "global conditional halfwidth bracket and classification")
                need(width!=0 or low>Q(settings["reading_error_Hz"]),"preserved matched-speed witness")
                counts["middle_boxes_checked"] += len(rects)
                counts["tolerance_brackets_checked"] += 1
                counts["target_met"] += value["target_met"]
    return {"status":"PASS",**counts}
