"""Verify closer secants and all refinement point signs independently."""

from collections import Counter
from fractions import Fraction as Q

from audit_crossings import concavity_bounds, spectral_interval
from audit_shared import pi_control
from run_joint import need


def audit(plan, bound, saved, result, marker):
    old, (_, geometry, models, steady, roots), _ = bound
    pi = tuple(map(Q, steady["pi_enclosure"]))
    pi_control(pi)
    length = geometry["span_m"]
    eta = geometry["root_m"] / length
    scale = geometry["flap_rigidity_N_m2"] / (geometry["structural_line_density_kg_m"] * length**4)
    fraction = old["fraction_scale"]
    target = Q(plan["target_width_rpm"])
    counts = Counter()
    need(all(result[k] == v for k, v in marker.items())
         and result["parent_study_sha256"] == plan["parent_study_sha256"], "unchanged source and method")
    for source, path in zip(saved["paths"], result["paths"], strict=True):
        fields = ("spring_index", "material_ppm", "joint_ppm", "pair", "common", "nominal_N_m_per_rad")
        need(all(path[k] == source[k] for k in fields), "same frozen adverse corner and profile pair")
        root = roots["cases"][path["spring_index"]]
        nominal = Q(root["alpha"])
        material, j, common = Q(path["material_ppm"], fraction), Q(path["joint_ppm"], fraction), Q(path["common"])

        def point(record, rpm):
            need(Q(record["rpm"]) == rpm and len(record["trials"]) == 2, "bound spectral probe speed")
            points = tuple((p * rpm / 30)**2 / scale for p in pi)
            forms = []
            for name, trial, d in zip(path["pair"], record["trials"], (1, -1), strict=True):
                need(len(trial["g"]) == steady["band_curvature_degree"] + 1, "registered curvature degree")
                forms.append(spectral_interval(models[name]["cells"], eta, trial, root["stationary"][name]["trial"],
                                               common * (1 + d * material), nominal * (1 + d * j), points))
            need(forms == [tuple(map(Q, x)) for x in record["eigenvalues"]], "reintegrated spectral interval")
            return rpm, forms

        group, = source["crossing_groups"]
        lo, hi = map(Q, group["rpm"])
        need(path["initial_rpm"] == group["rpm"] and group["endpoint_signs"] == [1, -1], "inherited sign bracket")
        unique = group["classification"] == "unique"
        offsets = [] if unique else plan["slope_offsets_rpm"]
        secants = path["new_secants"]
        need(len(secants) <= len(offsets), "bounded refinement secants")
        for offset, record in zip(offsets, secants):
            need(not unique and record["offset_rpm"] == offset and 0 <= lo - offset < hi + offset <= old["speed_range_rpm"][1],
                 "registered secant sequence and domain")
            samples = [point(row, rpm) for row, rpm in zip(record["points"], (lo - offset, lo, hi, hi + offset), strict=True)]
            low, high = concavity_bounds(samples)
            need(low <= high and list(map(Q, record["gap_slope"])) == [low, high], "verified concave secant difference")
            counts["new_secant_points"] += len(samples)
            unique = high < 0
        need(path["unique"] is unique and (unique or len(secants) == len(offsets)), "derived root uniqueness")

        probes = iter(path["point_probes"])
        if unique:
            counts["unique_paths"] += 1
            while hi - lo > target:
                decisive = False
                for part in map(Q, plan["probe_fractions"]):
                    probe = next(probes, None)
                    need(probe is not None, "complete point-probe chain")
                    rpm, (a, b) = point(probe, lo + part * (hi - lo))
                    sign = int(b[0] > a[1]) - int(b[1] < a[0])
                    need(probe["sign"] == sign, "independently derived point sign")
                    counts["point_signs_checked"] += 1
                    if sign:
                        lo, hi = (rpm, hi) if sign > 0 else (lo, rpm)
                        decisive = True
                        break
                if not decisive:
                    break
        need(next(probes, None) is None and list(map(Q, path["final_rpm"])) == [lo, hi], "same final enclosing interval")
        counts["target_width_reached"] += int(hi - lo <= target)
        counts["paths_verified"] += 1
    return {"status": "PASS", **counts}
