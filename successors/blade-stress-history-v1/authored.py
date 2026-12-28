"""Small authored quasi-static software fixtures; no observed blade loading."""

from copy import deepcopy


def request(history_id="simple", scales=(0., 1., 0.), times=(0., 20., 40.), surface=-1):
    spanwise_units = {"length": "m", "mass": "kg", "force": "N", "distributed_load": "N/m",
                      "moment": "N*m", "stress": "Pa", "density": "kg/m3", "temperature": "K",
                      "rotation": "rpm", "acceleration": "m/s2", "angle": "rad"}
    base = {"schema_version": "spanwise-blade-mechanics/1.0.0", "case_id": "authored-uniform-split-beam",
            "units": spanwise_units, "blade_count": 2, "rpm": 1500., "material_temperature_K": 288.15,
            "equivalent_transverse_acceleration_m_s2": 0.,
            "materials": [{"material_id": "nasa6061-partial", "kind": "nasa6061_partial_reference"}],
            "segments": [{"r_inner_m": a, "r_outer_m": b, "chord_m": .04, "thickness_m": .006,
                          "material_id": "nasa6061-partial", "aerodynamic_load_inner_N_m": 50/.45,
                          "aerodynamic_load_outer_N_m": 50/.45} for a, b in ((.05, .275), (.275, .5))],
            "criteria": {"min_slenderness": 10., "max_slope_rad": .05,
                         "max_deflection_span_fraction": .03, "max_normal_strain": .005},
            "provenance": {"geometry": "Authored uniform rectangular blade split at midspan; not an identified propeller.",
                           "loading": "Authored uniform positive flap loading of 50 N per blade at unit scale.",
                           "rights": "Original sensitivity fixture; no measured load data.", "evidence_class": "authored_sensitivity"}}
    return {"schema_version": "blade-stress-history-request/1.0.0", "history_id": history_id,
            "component_id": "authored-blade-A", "point": {"point_id": "midspan-fixed-surface",
                "interface_index": 1, "side": "outboard_section_limit", "surface_normalized_y": surface},
            "base_beam": deepcopy(base), "load_knots": [{"time_s": t, "flap_load_scale": s} for t, s in zip(times, scales)],
            "assumptions": {"quasi_static": True, "dynamics_validation": "not_established",
                "history_kind": "authored_closed_periodic_load_block", "interpolation": "piecewise_linear_load_scale",
                "frame": "fixed_blade_material_point"},
            "provenance": {"loading": "Authored piecewise-linear nonnegative flap scale; snapshots assumed quasi-static, dynamics unvalidated.",
                "identity": "One authored blade, one fixed side and material surface; no measured aircraft or rotor identity.",
                "rights": "Original authored fixture; NASA source supplies partial rho/E only.", "evidence_class": "authored_sensitivity"}}


def matrix():
    return [request("constant", (.5, .5, .5)), request(),
            request("nested", (0., 1., .25, .75, 0.), (0., 10., 20., 30., 40.)),
            request("plateau", (0., 0., 1., 1., .25, .25, .75, .75, 0., 0.),
                    (0., 4., 8., 12., 16., 20., 24., 28., 32., 40.)),
            request("repeated", (0., 1., 0., 1., 0.), (0., 20., 40., 60., 80.)),
            request("phase", (.5, 1., .5, 0., .5), (0., 10., 20., 30., 40.))]
