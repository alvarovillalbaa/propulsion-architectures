"""Verify speed-mismatch witnesses using independently integrated trial forms."""

from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256

from audit_domain import expected_query
from audit_resolved import mode_bounds
from audit_shared import check_cover, pi_control
from run_mismatch import encode, need, square_root


def audit(plan,bound,roles,previous,saved,marker):
    base,(_,geometry,models,steady,roots),_ = bound
    eta = geometry["root_m"]/geometry["span_m"]
    factor = geometry["flap_rigidity_N_m2"]/(geometry["structural_line_density_kg_m"]*geometry["span_m"]**4)
    pi = tuple(map(Q,steady["pi_enclosure"]))
    pi_control(pi)
    grid = 1 << plan["square_root_fraction_bits"]
    scale = square_root(factor,grid)
    profiles = steady["profiles"]
    ppm = base["fraction_scale"]
    error, gamma = 2*Q(plan["reading_error_Hz"]), Q(plan["gain_error_fraction"])
    nmin,nmax = map(Q,plan["speed_domain_rpm"])
    budget = plan["maximum_width_units"]
    target = plan["target_bracket_units"]
    need(saved["profiles"]==profiles==previous["profiles"] and all(saved[k]==v for k,v in marker.items()),
         "same sealed beam cases and study outcome")
    counts = Counter()
    for (index,material),prior,row in zip(roles,previous["roles"],saved["roles"],strict=True):
        joint = roots["cases"][index]
        alpha = Q(joint["alpha"])
        need((row["spring_index"],row["material_ppm"])==(index,material)
             and set(row["arms"])==set(plan["gain_modes"]), "complete calibration and spring roster")
        for mode,branch in row["arms"].items():
            earlier = prior["arms"][mode]
            lot,nominal = map(Q,earlier["upper_witness"]["point"])
            allowance = Q(earlier["attainable_at_ppm"],ppm)
            l,u = 1-gamma,1-gamma if mode=="shared" else 1+gamma

            def bounds(record,profile,s,t,n):
                name = profiles[profile]
                trial = record["trial"]
                need(len(trial["g"])==steady["band_curvature_degree"]+1, "same continuous trial degree")
                rigidity = lot*(1+Q(material,ppm)*(2*s-1))
                stiffness = alpha*(1+allowance*(2*t-1))
                k = tuple((n*p/30)**2/factor for p in pi)
                a,b = mode_bounds(models[name],joint["stationary"][name],trial,stiffness,rigidity,k,eta,counts)
                low = square_root(a,grid)[0]*scale[0]/(2*pi[1])
                high = square_root(b,grid)[1]*scale[1]/(2*pi[0])
                need(tuple(map(Q,record["Hz"]))==(low,high) and 0<=low<=high, "same independent modal enclosure")
                return low,high

            def verify(proof,width,status):
                gap = Q(width,plan["width_scale_per_rpm"])
                lo,hi = max(nmin,nominal-gap),min(nmax,nominal+gap)
                need(proof["width_units"]==width and 0<=width<=budget and tuple(map(Q,proof["speeds_rpm"]))==(lo,hi),
                     "clipped independent speed endpoints")
                a = bounds(proof["outboard"],0,Q(1),Q(1),lo)
                c = bounds(proof["complement"],2,Q(0),Q(0),hi)
                if status=="attainable":
                    s,t = map(Q,proof["middle"])
                    need(0<=s<=1 and 0<=t<=1, "one admitted fixed middle blade")
                    slow = bounds(proof["at_low_speed"],1,s,t,lo)
                    fast = bounds(proof["at_high_speed"],1,s,t,hi)
                    lower = l*a[0]-u*fast[1],l*slow[0]-u*c[1]
                    need(lower==tuple(map(Q,proof["gap_lower_Hz"])) and min(lower)>error,
                         "two universal adjacent inequalities with the same middle choice")
                    counts["attaining_adjacent_gaps"] += 2
                elif proof["kind"]=="outer":
                    outer = l*l*a[1]-u*u*c[0]
                    need(outer==Q(proof["outer_upper_Hz"]) and outer<=(l+u)*error,
                         "necessary combined condition fails")
                    counts["outer_exclusions"] += 1
                else:
                    need(proof["kind"]=="middle_cover" and len(proof["tiles"])<=plan["middle_tile_budget"],
                         "registered middle exclusion cover")
                    rects = []
                    for tile in proof["tiles"]:
                        x,y,z,w = map(Q,tile["tile"])
                        need(0<=x<z<=1 and 0<=y<w<=1, "admitted middle parameter tile")
                        soft = bounds(tile["soft_high"],1,x,y,hi)
                        stiff = bounds(tile["stiff_low"],1,z,w,lo)
                        upper = l*a[1]-u*soft[0],l*stiff[1]-u*c[0]
                        need(upper==tuple(map(Q,tile["gap_upper_Hz"])) and min(upper)<=error,
                             "some adjacent gap fails everywhere in the middle tile")
                        rects.append(((x,z),(y,w)))
                    check_cover(rects,(Q(0),Q(1)),(Q(0),Q(1)))
                    counts["middle_exclusion_tiles"] += len(rects)

            status = branch["status"]
            if status=="bracketed":
                low,high = 0,budget
                unsigned = set()
                endpoints = {}
                for event in branch["queries"]:
                    h = event["width_units"]
                    outcome = event["status"]
                    need(h==expected_query(low,high,unsigned,target), "registered mismatch query order")
                    if outcome=="attainable":
                        low,endpoints["lower"] = h,event["proof_sha256"]
                    elif outcome=="excluded":
                        high,endpoints["upper"] = h,event["proof_sha256"]
                    else:
                        need(outcome=="unresolved" and sha256(encode(event["detail"])).hexdigest()==event["proof_sha256"],
                             "preserved unsigned probe")
                        unsigned.add(h)
                    counts[outcome+"_queries"] += 1
                n = len(branch["queries"])
                need(n<=plan["maximum_queries"] and (n==plan["maximum_queries"] or expected_query(low,high,unsigned,target) is None)
                     and (low,high)==(branch["attainable_units"],branch["excluded_units"])
                     and branch["target_met"]==(high-low<=target), "reconstructed final width bracket")
                for side,pin in endpoints.items():
                    need(sha256(encode(branch[side])).hexdigest()==pin, "matching final certificate")
                verify(branch["lower"],low,"attainable")
                verify(branch["upper"],high,"excluded")
            elif status=="upper_open":
                top = branch["maximum_status"]
                need(top in ("attainable","unresolved"), "preserved open upper endpoint")
                verify(branch["lower"],budget if top=="attainable" else 0,"attainable")
            else:
                need(status=="unresolved_zero" and branch["zero_status"]=="unresolved",
                     "the inherited zero-width reversal stays valid")
                top = branch["maximum_status"]
                if top in ("attainable","excluded"):
                    verify(branch["maximum"],budget,top)
                else:
                    need(top=="unresolved", "preserved unsigned upper probe")
            counts[status+"_roles"] += 1
    return {"status":"PASS",**counts}
