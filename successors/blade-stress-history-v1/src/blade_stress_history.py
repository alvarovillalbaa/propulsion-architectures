"""Signed nominal stress at a fixed blade material point in an authored duty block."""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
from types import ModuleType

VERSION = "nominal-blade-stress-history/1.0.0"
REQUEST_VERSION = "blade-stress-history-request/1.0.0"
ROOT = Path(__file__).resolve().parents[3]
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
PINS = {
    "successors/spanwise-blade-v1/src/spanwise_blade.py": "e2e80f65eff60f1245895fb49c6ebb19618f0592e2c1696732ade6288f2ed7fb",
    "successors/propeller-material-v1/src/propeller_materials.py": "3f0134d78908d0456b065743def6ec03094d85979dc7ff99769a6a593cc37de9",
    "successors/nasa6061-reference-v1/src/nasa6061_reference.py": "6a80927a7b519aaa6f7127ea5210cc160b451ffc23b4740e651f357742192d51",
    "successors/nasa6061-reference-v1/parameters.json": "0e523cabe19f9cbf2a11ab87769b0e610bf633a41410127f5fc1f9ac05f699ef",
}
ASSUMPTIONS = {"quasi_static": True, "dynamics_validation": "not_established",
               "history_kind": "authored_closed_periodic_load_block",
               "interpolation": "piecewise_linear_load_scale", "frame": "fixed_blade_material_point"}
UNITS = {"time_s": "s", "normal_stress_Pa": "Pa", "force_N": "N", "moment_N_m": "N*m",
         "area_m2": "m2", "second_moment_m4": "m4", "length_m": "m"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()), "exact fields required")


def number(value, low, high):
    require(type(value) in (int, float) and low <= value <= high and math.isfinite(value),
            "finite number outside supported range")


def text(value):
    require(type(value) is str and 0 < len(value.strip()) <= 10000, "nonempty bounded identity required")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode()).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def _source():
    for name, expected in PINS.items():
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, "frozen mechanics source changed")
    require(hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == IMPLEMENTATION_SHA256,
            "history producer changed after import")
    return {**PINS, "successors/blade-stress-history-v1/src/blade_stress_history.py": IMPLEMENTATION_SHA256}


def _mechanics():
    name = "successors/spanwise-blade-v1/src/spanwise_blade.py"
    path = ROOT/name
    source = path.read_bytes()
    require(hashlib.sha256(source).hexdigest() == PINS[name], "frozen mechanics source changed")
    module = ModuleType("_pinned_spanwise_stress_history_v1")
    module.__file__ = str(path)
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def _configuration(base):
    result = {key: deepcopy(value) for key, value in base.items() if key not in ("case_id", "provenance")}
    for segment in result["segments"]:
        del segment["aerodynamic_load_inner_N_m"]
        del segment["aerodynamic_load_outer_N_m"]
    return result


def produce(request):
    """Evaluate a fixed signed surface channel; never convert RPM into cycles."""
    request = deepcopy(request)
    sources = _source()
    fields(request, "schema_version history_id component_id point base_beam load_knots assumptions provenance")
    require(request["schema_version"] == REQUEST_VERSION, "unsupported history request version")
    text(request["history_id"])
    text(request["component_id"])
    require(request["assumptions"] == ASSUMPTIONS and request["assumptions"]["quasi_static"] is True,
            "explicit authored quasi-static closed-block assumptions required")
    fields(request["provenance"], "loading identity rights evidence_class")
    for value in request["provenance"].values():
        text(value)
    require(request["provenance"]["evidence_class"] == "authored_sensitivity", "authored histories only")
    point = request["point"]
    fields(point, "point_id interface_index side surface_normalized_y")
    text(point["point_id"])
    require(type(point["interface_index"]) is int, "fixed integer interface index required")
    require(point["side"] in ("inboard_section_limit", "outboard_section_limit"), "one fixed section side required")
    require(type(point["surface_normalized_y"]) is int and point["surface_normalized_y"] in (-1, 1),
            "one signed free surface required")
    mechanics = _mechanics()
    base = request["base_beam"]
    mechanics.validate(base)
    require(0 <= point["interface_index"] <= len(base["segments"]), "point outside source interfaces")
    knots = request["load_knots"]
    require(type(knots) is list and 2 <= len(knots) <= 1024, "bounded authored load knots required")
    previous = -1.
    for knot in knots:
        fields(knot, "time_s flap_load_scale")
        number(knot["time_s"], 0, 1e6)
        number(knot["flap_load_scale"], 0, 100)
        require(knot["time_s"] > previous, "strictly increasing block-relative times required")
        previous = knot["time_s"]
    require(knots[0]["time_s"] == 0 and knots[-1]["time_s"] > 0, "positive block duration starting at zero required")
    require(knots[0]["flap_load_scale"] == knots[-1]["flap_load_scale"], "unclosed load block; no forced closure")
    digest(request)
    rows, material_point, material_reference, resolved_materials = [], None, None, None
    for index, knot in enumerate(knots):
        beam = deepcopy(base)
        beam["case_id"] = base["case_id"]+":history-knot-"+str(index)
        for segment in beam["segments"]:
            segment["aerodynamic_load_inner_N_m"] *= knot["flap_load_scale"]
            segment["aerodynamic_load_outer_N_m"] *= knot["flap_load_scale"]
        result = mechanics.evaluate(beam)
        interface = result["interfaces"][point["interface_index"]]
        section = interface[point["side"]]
        require(section is not None, "selected side has no blade material")
        segment_index = point["interface_index"]-(point["side"] == "inboard_section_limit")
        segment = base["segments"][segment_index]
        identity = {**point, "radius_m": interface["radius_m"], "material_id": section["material_id"],
                    "chord_m": segment["chord_m"], "thickness_m": segment["thickness_m"]}
        if material_point is None:
            material_point = identity
            resolved_materials = deepcopy(result["materials"])
            material = next(m for m in result["materials"] if m["material_id"] == section["material_id"])
            material_reference = {"material_id": material["material_id"], "evidence_class": material["evidence_class"],
                                  "density_kg_m3": material["density_kg_m3"], "youngs_modulus_Pa": material["youngs_modulus_Pa"],
                                  "resolved_reference_sha256": digest(material), "qualified_allowable_stress_Pa": None,
                                  "qualified_fatigue_curve": None}
        require(identity == material_point, "fixed material point changed")
        require(result["materials"] == resolved_materials, "fixed material parameterization changed")
        axial, bending = section["centrifugal_normal_stress_Pa"], section["surface_bending_stress_Pa"]
        stress = axial+point["surface_normalized_y"]*bending
        number(stress, -1e100, 1e100)
        rows.append({"time_s": knot["time_s"], "flap_load_scale": knot["flap_load_scale"],
                     "normal_stress_Pa": stress, "centrifugal_normal_stress_Pa": axial,
                     "surface_bending_stress_Pa": bending, "surface_transverse_shear_stress_Pa": 0.,
                     "axial_force_N": section["axial_force_N"], "bending_moment_N_m": section["bending_moment_N_m"],
                     "area_m2": section["area_m2"], "second_moment_m4": section["second_moment_m4"],
                     "source_input_sha256": result["input_sha256"], "source_calculation_sha256": result["calculation_sha256"],
                     "source_domain_status": result["status"], "source_domain_reasons": result["domain_reasons"]})
    require(rows[0]["normal_stress_Pa"] == rows[-1]["normal_stress_Pa"], "computed stress block is not closed")
    eligible = all(row["source_domain_status"] == "computed_within_declared_1D_domain" for row in rows)
    configuration = _configuration(base)
    point_hash = digest({"component_id": request["component_id"], "configuration": configuration, "point": material_point})
    return {"schema_version": VERSION, "history_id": request["history_id"], "component_id": request["component_id"],
            "status": "produced" if eligible else "refused_source_domain", "eligible_for_cycle_counting": eligible,
            "input_sha256": digest(request), "source_sha256": sources,
            "calculation_sha256": digest({"version": VERSION, "input": request, "sources": sources}),
            "fixed_configuration": configuration, "configuration_sha256": digest(configuration),
            "material_point": material_point, "material_point_sha256": point_hash,
            "material_reference": material_reference, "resolved_materials": resolved_materials,
            "base_beam": deepcopy(base), "provenance": deepcopy(request["provenance"]),
            "units": dict(UNITS), "stress_channel": "signed_nominal_uniaxial_surface_normal_stress",
            "stress_equation": "sigma=N/A+surface_normalized_y*M*thickness/(2I); surface shear=0 in source model",
            "assumptions": deepcopy(ASSUMPTIONS), "period_s": knots[-1]["time_s"],
            "samples": rows, "scheduled_knots": len(knots), "evaluated_knots": len(rows),
            "failed_domain_knots": [i for i, row in enumerate(rows) if row["source_domain_reasons"]],
            "qualified_fatigue_curve": None, "physical_Miner_damage": None, "remaining_life": None,
            "new_measurements": 0, "physical_validation": False, "maintenance_authority": "none",
            "limits": ["Authored quasi-static duty block; timing does not validate neglected dynamics or measured reversal completeness.",
                       "A fixed signed material surface is tracked. Spatial maxima and unsigned von Mises envelopes are not stress histories.",
                       "Steady RPM and steady load do not imply a stress cycle; RPM is not converted to cycle count.",
                       "Nominal beam stress is not a local notch/retention history; no vibration, torsion, aeroelasticity, fatigue curve or life is qualified."]}


def write_exclusive(path, history):
    """Write one immutable local payload and return its raw-byte pin."""
    raw = encoded(history)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    return {"payload_sha256": hashlib.sha256(raw).hexdigest(), "payload_bytes": len(raw),
            "producer_version": VERSION, "source_sha256": history["source_sha256"],
            "history_id": history["history_id"], "component_id": history["component_id"],
            "configuration_sha256": history["configuration_sha256"],
            "material_point_sha256": history["material_point_sha256"]}
