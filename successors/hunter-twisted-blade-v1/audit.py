"""Verify paired rows against an independently assembled Ritz solution."""

from decimal import Decimal as D
from math import fsum

from ritz import reference, ritz_matrix
from run import require


def verify(plan,sections,obs,controls,mark,saved):
    require(all(saved[k]==v for k,v in mark.items()),"same source method and captured roster")
    h,root = map(float,(plan["station_spacing_m"],plan["root_radius_m"]))
    order = plan["ritz_order_per_direction"]
    maximum = {arm:0. for arm in plan["variants"]}
    counts = {arm:0 for arm in plan["variants"]}
    differences = []
    for r, row in zip(obs+controls,saved["observations"],strict=True):
        require(all(row[k]==v for k,v in r.items()),"literal source observations and computed controls")
        require(len(row["meshes"])==len(plan["elements_per_segment"]),"full mesh schedule")
        matrix = ritz_matrix(sections,root,h,r["pitch_deg"],order)
        for arm in plan["variants"]:
            value = reference(matrix,r["rpm"],arm=="rotating_frame")[r["mode"]-1]
            fine, coarse = (mesh[arm] for mesh in row["meshes"][-1:-3:-1])
            maximum[arm] = max(maximum[arm],abs(value-fine))
            counts[arm] += 1
            differences.append(abs(fine-coarse))
    require(round(max(differences),6)==saved["mesh_refinement_max_Hz"],"source mesh comparison")
    require((max(differences)<=float(plan["fine_mesh_agreement_Hz"]))==saved["mesh_refinement_pass"],"same mesh decision")

    controls_rpm = (0,1500,3500,6000)
    baselines = [reference(ritz_matrix(sections,root,h,p,order),rpm,False)
                 for rpm in controls_rpm for p in plan["pitches_deg"]]
    pitch_count = len(plan["pitches_deg"])
    pitch_check = max(abs(v-e) for k,row in enumerate(baselines)
                      for v,e in zip(row,baselines[k-k%pitch_count]))
    require(pitch_check < 1e-6,"isotropic spin tension alone is pitch invariant")

    groups = 0
    for mode, pitches in saved["summary"].items():
        for p, out in pitches.items():
            subset = [r for r in saved["observations"][:len(obs)]
                      if r["mode"]==int(mode) and (p=="all" or r["pitch_deg"]==int(p))]
            require(len(subset)==out["rows"],"same group denominator")
            for arm, expected in out["comparison"].items():
                values = [r["hunter_calculated_Hz"] if arm=="hunter" else r["meshes"][-1][arm] for r in subset]
                errors = [abs((D(str(v))-D(str(r["observed_Hz"])))/D(str(r["observed_Hz"]))) for v,r in zip(values,subset)]
                require(sum(e<=D(plan["descriptive_relative_error_threshold"]) for e in errors)==expected["within_threshold"]
                        and abs(fsum(map(float,errors))/len(errors)-expected["mean_abs_relative"])<=5.001e-10
                        and abs(float(max(errors))-expected["max_abs_relative"])<=5.001e-10,
                        "independent relative-error arithmetic")
                if mode=="1":
                    agreement = sum((60*D(str(v))>r["rpm"])==(60*D(str(r["observed_Hz"]))>r["rpm"]) for v,r in zip(values,subset))
                    require(agreement==expected["matched_side_of_shaft_frequency"],"exact signed shaft-frequency comparisons")
                groups += 1
    return {"status":"PASS","measured_rows":len(obs),"computed_only_rows":len(controls),
            "independent_cases":counts,"maximum_difference_Hz":{a:round(v,8) for a,v in maximum.items()},
            "independent_agreement_pass":max(maximum.values()) <= float(plan["independent_agreement_Hz"]),
            "tension_only_pitch_controls":len(baselines),"tension_only_pitch_invariance_max_Hz":round(pitch_check,12),
            "summary_groups_checked":groups}
