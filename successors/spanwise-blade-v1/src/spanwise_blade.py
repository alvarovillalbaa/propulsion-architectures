"""Nominal spanwise equilibrium and unprestressed bending of a radial blade beam."""

from copy import deepcopy
from decimal import Context, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
import hashlib
import importlib.util
import json
import math
from pathlib import Path

VERSION = "spanwise-blade-mechanics/1.0.0"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
PINS = {
    "successors/propeller-material-v1/src/propeller_materials.py": "3f0134d78908d0456b065743def6ec03094d85979dc7ff99769a6a593cc37de9",
    "successors/nasa6061-reference-v1/src/nasa6061_reference.py": "6a80927a7b519aaa6f7127ea5210cc160b451ffc23b4740e651f357742192d51",
    "successors/nasa6061-reference-v1/parameters.json": "0e523cabe19f9cbf2a11ab87769b0e610bf633a41410127f5fc1f9ac05f699ef",
}
UNITS = {"length": "m", "mass": "kg", "force": "N", "distributed_load": "N/m",
         "moment": "N*m", "stress": "Pa", "density": "kg/m3", "temperature": "K",
         "rotation": "rpm", "acceleration": "m/s2", "angle": "rad"}


def digest(value):
    try:
        encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, TypeError) as exc:
        raise ValueError("finite JSON input required") from exc
    return hashlib.sha256(encoded.encode()).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()), "exact record fields required")


def number(value, low, high):
    require(type(value) in (int, float) and low <= value <= high and math.isfinite(value),
            "finite number outside supported domain")


def text(value):
    require(type(value) is str and 0 < len(value.strip()) <= 10000, "nonempty bounded text required")


def _bound_module(relative, name):
    path = ROOT/relative
    source = path.read_bytes()
    require(hashlib.sha256(source).hexdigest() == PINS[relative], "pinned producer source changed")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    # Execute exactly the hashed repository-owned bytes, without a cached pyc
    # selected by matching timestamps. These are pinned numerical modules.
    exec(compile(source, str(path), "exec"), module.__dict__)
    require(Path(module.__file__).resolve() == path.resolve(), "producer import origin changed")
    return module


def _sources():
    for relative, expected in PINS.items():
        require(hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == expected,
                "pinned numerical/material source changed")
    require(hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == IMPLEMENTATION_SHA256,
            "consumer source changed after import")
    return {**PINS, "spanwise_blade.py": IMPLEMENTATION_SHA256}


def _materials(declarations, temperature):
    require(type(declarations) is list and 1 <= len(declarations) <= 16, "bounded material list required")
    resolved = {}
    for declaration in declarations:
        require(type(declaration) is dict, "material declaration required")
        kind = declaration.get("kind")
        if kind == "nasa6061_partial_reference":
            fields(declaration, "material_id kind")
            # Pin the consumer's numeric context as well as producer bytes.
            # Producer source and its archived results are never changed.
            context = Context(prec=50, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                              capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])
            with localcontext(context):
                producer = _bound_module("successors/nasa6061-reference-v1/src/nasa6061_reference.py", "_spanwise_nasa6061_v1")
                reference = producer.evaluate(temperature)
            require(reference["implementation_sha256"] == PINS["successors/nasa6061-reference-v1/src/nasa6061_reference.py"] and
                    reference["parameter_file_sha256"] == PINS["successors/nasa6061-reference-v1/parameters.json"],
                    "material reference binding differs")
            card = reference["partial_material_card"]
            material = {"density_kg_m3": card["density_kg_m3"], "youngs_modulus_Pa": card["youngs_modulus_Pa"],
                        "evidence_class": "sourced_report_parameterization", "reference": reference,
                        "consumer_decimal_context": {"precision": 50, "rounding": "ROUND_HALF_EVEN", "Emin": -999999,
                                                     "Emax": 999999, "clamp": 0,
                                                     "traps": ["InvalidOperation", "DivisionByZero", "Overflow"]}}
        elif kind == "authored_isotropic_sensitivity":
            fields(declaration, "material_id kind density_kg_m3 youngs_modulus_Pa temperature_min_K temperature_max_K provenance")
            number(declaration["density_kg_m3"], 1e-3, 1e7)
            number(declaration["youngs_modulus_Pa"], 1, 1e16)
            number(declaration["temperature_min_K"], 1, 1e5)
            number(declaration["temperature_max_K"], 1, 1e5)
            require(declaration["temperature_min_K"] <= temperature <= declaration["temperature_max_K"],
                    "material temperature outside declared domain")
            text(declaration["provenance"])
            material = {"density_kg_m3": declaration["density_kg_m3"],
                        "youngs_modulus_Pa": declaration["youngs_modulus_Pa"],
                        "evidence_class": "authored_sensitivity", "reference": deepcopy(declaration)}
        else:
            raise ValueError("unsupported material parameterization")
        identity = declaration["material_id"]
        text(identity)
        require(identity not in resolved, "duplicate material identity")
        # Strength is deliberately not completed from the source's reference yield.
        resolved[identity] = {"material_id": identity, **material,
                              "qualified_allowable_stress_Pa": None, "strength_assessment": "not_available"}
    return resolved


def validate(record):
    fields(record, "schema_version case_id units blade_count rpm material_temperature_K equivalent_transverse_acceleration_m_s2 materials segments criteria provenance")
    require(record["schema_version"] == VERSION and record["units"] == UNITS, "unsupported version or units")
    text(record["case_id"])
    require(type(record["blade_count"]) is int and 1 <= record["blade_count"] <= 64, "bounded integer blade count required")
    number(record["rpm"], 0, 1e7)
    number(record["material_temperature_K"], 1, 1e5)
    number(record["equivalent_transverse_acceleration_m_s2"], 0, 1e4)
    segments = record["segments"]
    require(type(segments) is list and 1 <= len(segments) <= 64, "one to64 segments required")
    previous = None
    for segment in segments:
        fields(segment, "r_inner_m r_outer_m chord_m thickness_m material_id aerodynamic_load_inner_N_m aerodynamic_load_outer_N_m")
        number(segment["r_inner_m"], 0, 100)
        number(segment["r_outer_m"], 0, 100)
        require(segment["r_outer_m"]-segment["r_inner_m"] >= 1e-6, "segment span below supported resolution")
        require(previous is None or segment["r_inner_m"] == previous, "exact contiguous segment boundaries required")
        previous = segment["r_outer_m"]
        number(segment["chord_m"], 1e-6, 10)
        number(segment["thickness_m"], 1e-6, 10)
        number(segment["aerodynamic_load_inner_N_m"], 0, 1e8)
        number(segment["aerodynamic_load_outer_N_m"], 0, 1e8)
        text(segment["material_id"])
    criteria = record["criteria"]
    fields(criteria, "min_slenderness max_slope_rad max_deflection_span_fraction max_normal_strain")
    number(criteria["min_slenderness"], 5, 1e6)
    number(criteria["max_slope_rad"], 1e-12, .1)
    number(criteria["max_deflection_span_fraction"], 1e-12, .05)
    number(criteria["max_normal_strain"], 1e-12, .01)
    fields(record["provenance"], "geometry loading rights evidence_class")
    for value in record["provenance"].values():
        text(value)
    require(record["provenance"]["evidence_class"] == "authored_sensitivity",
            "spanwise geometry/loading are authored assumptions")
    digest(record)


def _section(segment, material, normal, shear_force, moment, vm):
    area = segment["chord_m"]*segment["thickness_m"]
    inertia = segment["chord_m"]*segment["thickness_m"]**3/12
    axial = normal/area
    bending = moment*segment["thickness_m"]/(2*inertia)
    shear = 1.5*shear_force/area
    stress, z = vm(axial, bending, shear)
    return {"axial_force_N": normal, "transverse_shear_N": shear_force, "bending_moment_N_m": moment,
            "centrifugal_normal_stress_Pa": axial, "surface_bending_stress_Pa": bending,
            "maximum_transverse_shear_stress_Pa": shear,
            "maximum_nominal_von_mises_Pa": stress, "maximizer_normalized_y": z,
            "maximum_linearized_normal_strain": (axial+bending)/material["youngs_modulus_Pa"],
            "area_m2": area, "second_moment_m4": inertia,
            "material_id": segment["material_id"], "qualified_allowable_stress_Pa": None}


def evaluate(record):
    """Compute one-sided nominal sections and unprestressed beam compliance only."""
    record = deepcopy(record)
    sources = _sources()
    validate(record)
    materials = _materials(record["materials"], record["material_temperature_K"])
    require({segment["material_id"] for segment in record["segments"]} == set(materials),
            "every declared material must be used and every segment material resolved")
    numerical = _bound_module("successors/propeller-material-v1/src/propeller_materials.py", "_spanwise_section_vm_v1")
    vm = numerical.max_von_mises
    omega = record["rpm"]*2*math.pi/60
    acceleration = record["equivalent_transverse_acceleration_m_s2"]
    root = record["segments"][0]["r_inner_m"]
    tip = record["segments"][-1]["r_outer_m"]
    span = tip-root
    normal = shear_force = moment = mass = radial_mass_moment = 0.
    aerodynamic_force = inertial_force = first_load_moment = 0.
    rows = []
    # Integrate equilibrium from the free tip to the clamp. Positive endpoint q
    # makes total q nonnegative everywhere in each linear-load segment.
    for index in reversed(range(len(record["segments"]))):
        segment = record["segments"][index]
        material = materials[segment["material_id"]]
        length = segment["r_outer_m"]-segment["r_inner_m"]
        area = segment["chord_m"]*segment["thickness_m"]
        inertia = area*segment["thickness_m"]**2/12
        line_mass = material["density_kg_m3"]*area
        body_q = line_mass*acceleration
        aero0, aero1 = segment["aerodynamic_load_inner_N_m"], segment["aerodynamic_load_outer_N_m"]
        q0, q1 = aero0+body_q, aero1+body_q
        outer = _section(segment, material, normal, shear_force, moment, vm)
        outer_moment, outer_shear = moment, shear_force
        moment += shear_force*length+length**2*(q0+2*q1)/6
        shear_force += length*(q0+q1)/2
        radial_integral = line_mass*length*(segment["r_inner_m"]+segment["r_outer_m"])/2
        normal += omega**2*radial_integral
        inner = _section(segment, material, normal, shear_force, moment, vm)
        # Positive formulas avoid cancellation of global-radius powers. These
        # integrate M/(EI) and (length-u)M/(EI) exactly for linear q, constant EI.
        curvature_integral = (outer_moment*length+outer_shear*length**2/2+
                              (q0+3*q1)*length**3/24)/(material["youngs_modulus_Pa"]*inertia)
        local_displacement = (outer_moment*length**2/2+outer_shear*length**3/3+
                              (4*q0+11*q1)*length**4/120)/(material["youngs_modulus_Pa"]*inertia)
        mass += line_mass*length
        radial_mass_moment += radial_integral
        aero_force = length*(aero0+aero1)/2
        body_force = body_q*length
        aerodynamic_force += aero_force
        inertial_force += body_force
        first_load_moment += ((aero_force+body_force)*(segment["r_inner_m"]-root)+
                             length**2*(q0+2*q1)/6)
        rows.append({"segment_index": index, "r_inner_m": segment["r_inner_m"], "r_outer_m": segment["r_outer_m"],
                     "q_inner_N_m": q0, "q_outer_N_m": q1, "inertial_line_load_N_m": body_q,
                     "blade_segment_mass_kg": line_mass*length,
                     "inner_section": inner, "outer_section": outer,
                     "curvature_integral_rad": curvature_integral,
                     "zero_initial_slope_displacement_m": local_displacement})
    rows.reverse()
    displacement = slope = 0.
    interfaces = []
    for index, row in enumerate(rows):
        row["inner_deflection_m"], row["inner_slope_rad"] = displacement, slope
        displacement += slope*(row["r_outer_m"]-row["r_inner_m"])+row["zero_initial_slope_displacement_m"]
        slope += row["curvature_integral_rad"]
        row["outer_deflection_m"], row["outer_slope_rad"] = displacement, slope
        interfaces.append({"radius_m": row["r_inner_m"],
                           "inboard_section_limit": rows[index-1]["outer_section"] if index else None,
                           "outboard_section_limit": row["inner_section"],
                           "deflection_m": row["inner_deflection_m"], "slope_rad": row["inner_slope_rad"]})
    interfaces.append({"radius_m": tip, "inboard_section_limit": rows[-1]["outer_section"],
                       "outboard_section_limit": None, "deflection_m": displacement, "slope_rad": slope})
    # Within a segment all N,V,M and a,b,c are nonnegative and decrease outboard.
    # With constant section/material, the maximum over thickness therefore also
    # decreases. Interfaces retain BOTH limits; no 3D step concentration is modeled.
    maximum = max(row["inner_section"]["maximum_nominal_von_mises_Pa"] for row in rows)
    candidates = [{"segment_index": row["segment_index"], "radius_m": row["r_inner_m"],
                   "side": "outboard section limit"} for row in rows
                  if row["inner_section"]["maximum_nominal_von_mises_Pa"] == maximum]
    slenderness = span/max(max(s["chord_m"], s["thickness_m"]) for s in record["segments"])
    domain = []
    criteria = record["criteria"]
    if slenderness < criteria["min_slenderness"]:
        domain.append("global_beam_slenderness")
    if slope > criteria["max_slope_rad"]:
        domain.append("small_slope")
    if displacement/span > criteria["max_deflection_span_fraction"]:
        domain.append("small_deflection")
    normal_strain = max(row["inner_section"]["maximum_linearized_normal_strain"] for row in rows)
    if normal_strain > criteria["max_normal_strain"]:
        domain.append("small_normal_strain")
    result = {"schema_version": VERSION, "case_id": record["case_id"], "input_sha256": digest(record),
              "source_sha256": sources,
              "calculation_sha256": digest({"model": VERSION, "input": record, "sources": sources}),
              "status": "outside_declared_1D_domain" if domain else "computed_within_declared_1D_domain",
              "boundary_conditions": "clamped root; force/moment-free outer tip",
              "blade_count": record["blade_count"],
              "domain_reasons": domain, "root_radius_m": root, "tip_radius_m": tip, "span_m": span,
              "angular_speed_rad_s": omega, "global_slenderness": slenderness,
              "one_blade_mass_kg": mass, "all_blades_mass_kg": record["blade_count"]*mass,
              "full_rotor_assembly_mass_kg": None, "materials": list(materials.values()),
              "one_blade_aerodynamic_force_N": aerodynamic_force,
              "one_blade_equivalent_inertial_force_N": inertial_force,
              "root_transverse_force_N": shear_force, "root_bending_moment_N_m": moment,
              "root_centrifugal_force_N": normal, "radial_mass_centroid_m": radial_mass_moment/mass,
              "force_balance_residual_N": shear_force-aerodynamic_force-inertial_force,
              "moment_balance_residual_N_m": moment-first_load_moment,
              "unprestressed_tip_deflection_m": displacement, "tip_slope_rad": slope,
              "maximum_linearized_normal_strain": normal_strain,
              "maximum_nominal_von_mises_Pa": maximum, "maximum_stress_candidates": candidates,
              "maximum_location_scope": ("entire span has zero nominal stress" if maximum == 0 else
                                         "all equal maximizing inboard-segment candidates in binary64; uniqueness not asserted"),
              "segments": rows, "interfaces": interfaces,
              "qualified_allowable_stress_Pa": None, "strength_assessment": "not_available",
              "shear_strain_assessment": "not_available",
              "actual_aerodynamic_loading": "not_solved", "centrifugal_stiffening": "not_modeled",
              "physical_feasibility": "not_established", "flight_authority": "none",
              "new_measurements": 0,
              "limitations": [
                  "Nonnegative caller-prescribed distributed flap loads on straight radial piecewise-prismatic isotropic sections.",
                  "Equivalent transverse acceleration specifies static force per mass in the positive flap-load direction, not an aircraft motion solution.",
                  "Nominal one-dimensional stresses only; neither three-dimensional concentrations at steps nor retention are modeled.",
                  "Unprestressed Euler-Bernoulli compliance excludes centrifugal stiffening, shear deflection, torsion, vibration, fatigue and thermal gradients.",
                  "The authored small-strain check bounds linearized normal strain only; shear strain and the actual elastic-strength domain are not qualified.",
                  "No airfoil/pitch/torque/thrust-capability, allowable, assembly mass or complete rotor qualification follows.",
              ]}
    digest(result)
    return result
