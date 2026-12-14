"""Authored nominal beam loads and geometry, never measured blade designs."""

from copy import deepcopy
import json
from pathlib import Path


def example():
    return json.loads((Path(__file__).resolve().parent/"examples/beam.json").read_text())


def subdivide(record, count):
    result = deepcopy(record)
    segments = []
    for original in record["segments"]:
        low, high = original["r_inner_m"], original["r_outer_m"]
        cuts = [low+(high-low)*i/count for i in range(count)]+[high]
        q0, q1 = original["aerodynamic_load_inner_N_m"], original["aerodynamic_load_outer_N_m"]
        for i in range(count):
            segment = dict(original, r_inner_m=cuts[i], r_outer_m=cuts[i+1],
                           aerodynamic_load_inner_N_m=q0+(q1-q0)*i/count,
                           aerodynamic_load_outer_N_m=q0+(q1-q0)*(i+1)/count)
            segments.append(segment)
    result["segments"] = segments
    return result


def cases():
    uniform = example()
    triangular = deepcopy(uniform)
    triangular["segments"][0].update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=100/.45)
    weak = subdivide(uniform, 2)
    weak["segments"][1]["thickness_m"] /= 4
    nasa = deepcopy(uniform)
    nasa["materials"] = [{"material_id": "NASA6061", "kind": "nasa6061_partial_reference"}]
    nasa["segments"][0]["material_id"] = "NASA6061"
    nasa_triangular = deepcopy(nasa)
    nasa_triangular["segments"][0].update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=100/.45)
    body = deepcopy(nasa)
    body["segments"][0].update(aerodynamic_load_inner_N_m=0., aerodynamic_load_outer_N_m=0.)
    body["equivalent_transverse_acceleration_m_s2"] = 25.
    wide = deepcopy(uniform)
    wide["segments"][0]["chord_m"] = .2
    flexible = deepcopy(uniform)
    flexible["materials"][0]["youngs_modulus_Pa"] = 1e8
    result = dict(uniform=uniform, outward_triangular=triangular, thin_outer_half=weak,
                  nasa_uniform=nasa, nasa_triangular=nasa_triangular, nasa_inertial_only=body,
                  outside_slenderness=wide, outside_small_deformation=flexible)
    for name, record in result.items():
        record["case_id"] = "T2-spanwise-"+name
    return result
