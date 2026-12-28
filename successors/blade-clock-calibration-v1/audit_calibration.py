"""Reconstruct calibrated first-mode gaps from independent modal integrals."""

from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise

from audit_joint import margin
from audit_resolved import mode_bounds, search_trace
from audit_shared import check_cover, pi_control
from run_resolved import need, square_root


def audit(plan,bound,roles,previous,study,marker):
    base,(_,geometry,models,steady,roots),_ = bound
    lot_range = tuple(map(Q,plan["common_rigidity_factor"]))
    rpm_range = tuple(map(Q,plan["speed_domain_rpm"]))
    pi = tuple(map(Q,steady["pi_enclosure"]))
    pi_control(pi)
    rigidity, length = geometry["flap_rigidity_N_m2"], geometry["span_m"]
    eta = geometry["root_m"]/length
    scale = rigidity/(geometry["structural_line_density_kg_m"]*length**4)
    grid = 1 << plan["square_root_fraction_bits"]
    conversion = square_root(scale,grid)
    eps = Q(plan["reading_error_Hz"])
    gamma = Q(plan["gain_error_fraction"])
    attenuation, amplification = 1-gamma,1+gamma
    need(0 < gamma < 1 and attenuation+amplification==2
         and amplification**2-attenuation**2==4*gamma, "admissible gain interval")
    profiles = steady["profiles"]
    outer = profiles[0],profiles[-1]
    need(study["profiles"]==profiles==previous["profiles"] and all(study[k]==v for k,v in marker.items()),
         "same physical domain and calibration outcome")
    counts = Counter()
    for (index,material),prior,row in zip(roles,previous["roles"],study["roles"],strict=True):
        joint = roots["cases"][index]
        alpha = Q(joint["alpha"])
        ppm = base["fraction_scale"]
        need((row["spring_index"],row["material_ppm"],Q(row["nominal_N_m_per_rad"]))
             == (index,material,alpha*rigidity/length)
             and set(row["arms"])==set(plan["gain_modes"]), "complete spring and calibration roster")
        for mode,branch in row["arms"].items():
            low,high = search_trace(plan,base,prior,branch,counts)

            def verify(proof,pair,lot,speed,allowance,reverse):
                flex = 1+Q(material,ppm),1-Q(material,ppm)
                stiffness = alpha*(1+Q(allowance,ppm)),alpha*(1-Q(allowance,ppm))
                trials = proof["trials"]
                need(len(trials)==2 and all(len(t["g"])==steady["band_curvature_degree"]+1 for t in trials),
                     "literal trial dimensions")
                inputs = pair,trials,flex,stiffness
                names,vectors,bends,supports = (x[::-1] for x in inputs) if reverse else inputs
                gap = margin(models,vectors,names,lot,speed,bends,supports,joint["stationary"],eta,scale,pi,counts)
                need(gap==Q(proof["eigenvalue_gap_lower"]) and (not reverse or gap>0),
                     "same continuous spectral margin")
                if not reverse and gap>=0:
                    spread = total = Q(0)
                else:
                    k = tuple((p*speed[0]/30)**2/scale for p in pi)
                    ranges = [mode_bounds(models[name],joint["stationary"][name],trial,spring,lot[0]*bending,
                                          k,eta,counts)
                              for name,trial,bending,spring in zip(pair,trials,flex,stiffness,strict=True)]
                    side = int(reverse)
                    root_sum = sum(square_root(limits[side],grid)[side] for limits in ranges)
                    need(root_sum>0,"positive reconstructed mode roots")
                    spread = abs(gap)*conversion[1-side]/(2*pi[side]*root_sum)
                    total = root_sum*conversion[side]/(2*pi[1-side])
                if mode=="shared":
                    corrected = attenuation*spread
                else:
                    a,b = (attenuation**2,amplification**2) if pair==outer else (attenuation,amplification)
                    corrected = ((a+b)*spread-(b-a)*total)/2
                threshold = (4 if pair==outer else 2)*eps
                need(Q(proof["difference_bound_Hz"])==spread and Q(proof["frequency_sum_bound_Hz"])==total
                     and Q(proof["calibrated_margin_bound_Hz"])==corrected
                     and (corrected>threshold if reverse else corrected<=threshold),
                     "independent calibrated difference and joint middle-frequency inequality")

            cover = []
            for tile in branch["lower_cover"]:
                a,p,b,q = map(Q,tile["box"])
                need(lot_range[0]<=a<b<=lot_range[1] and rpm_range[0]<=p<q<=rpm_range[1],
                     "admissible exclusion rectangle")
                verify(tile,outer,(a,b),(p,q),low,False)
                cover.append(((a,b),(p,q)))
            check_cover(cover,lot_range,rpm_range)
            counts["lower_rectangles_verified"] += len(cover)
            attaining = branch["upper_witness"]
            if high is not None:
                c,n = map(Q,attaining["point"])
                need(lot_range[0]<=c<=lot_range[1] and rpm_range[0]<=n<=rpm_range[1],
                     "one common attaining speed and bending scale")
                for pair,proof in zip((outer,*pairwise(profiles)),attaining["comparisons"],strict=True):
                    need(tuple(proof["pair"])==pair and proof["joint_ppm"]==high,
                         "one scatter allowance for all simultaneous inequalities")
                    verify(proof,pair,(c,c),(n,n),high,True)
                    counts["attaining_gaps_verified"] += 1
            else:
                need(attaining is None,"open upper endpoint retained")
            counts["calibration_roles_verified"] += 1
        shared,independent = (row["arms"][mode] for mode in ("shared","independent"))
        sh,ih = shared["attainable_at_ppm"],independent["attainable_at_ppm"]
        penalty = None if sh is None or ih is None else [
            max(0,independent["excluded_through_ppm"]-sh), ih-shared["excluded_through_ppm"]]
        need(row["independent_minus_shared_ppm"]==penalty
             and (penalty is None or 0<=penalty[0]<=penalty[1]), "same proven difference between model thresholds")
    return {"status":"PASS",**counts}
