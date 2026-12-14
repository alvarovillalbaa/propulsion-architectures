"""Ideal disk power and nominal isotropic prismatic-blade material screening."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys


VERSION = "propeller-material-screen/1.0.0"
IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
UNITS = {"length": "m", "mass": "kg", "force": "N", "power": "W", "stress": "Pa",
         "temperature": "K", "rotation": "rpm", "time": "s"}


def digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, TypeError) as exc:
        raise ValueError("finite JSON input required") from exc
    return hashlib.sha256(raw.encode()).hexdigest()


def fields(value, expected, name):
    if not isinstance(value, dict) or set(value) != set(expected.split()):
        raise ValueError(f"{name}: exact declared fields required")


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name}: nonempty text required")


def number(value, name, low, high, *, positive=False):
    if (isinstance(value, bool) or not isinstance(value, (float, int))
            or not low <= value <= high or not math.isfinite(value)
            or (positive and value <= 0)):
        raise ValueError(f"{name}: outside finite supported numeric range")
    return value


def max_von_mises(axial, bending, shear):
    """Maximize the nominal beam stress over z=2y/h in [-1,1].

    sigma=axial+bending*z; tau=shear*(1-z*z). Nonnegative inputs place
    a maximizer in [0,1]. Evaluate endpoints and bracketed cubic stationary
    points, rather than adding stress maxima that occur at different locations.
    Returns (stress_Pa, z). No stress concentration or material fatigue law.
    """
    for value in (axial, bending, shear):
        number(value, "nominal stress", 0, 1e100)
    scale = max(axial, bending, shear)
    if scale == 0:
        return 0., 0.
    a, b, c = axial/scale, bending/scale, shear/scale
    candidates = [0., 1.]

    def derivative(z):
        return 2*a*b+2*(b*b-6*c*c)*z+12*c*c*z**3

    if c and 6*c*c > b*b:
        minimum = math.sqrt((6*c*c-b*b)/(18*c*c))
        if derivative(minimum) < 0:
            for left, right in ((0., minimum), (minimum, 1.)):
                fl, fr = derivative(left), derivative(right)
                if fl == 0:
                    candidates.append(left)
                elif fr == 0:
                    candidates.append(right)
                else:
                    for _ in range(64):
                        middle = (left+right)/2
                        fm = derivative(middle)
                        if (fm < 0) == (fl < 0):
                            left, fl = middle, fm
                        else:
                            right = middle
                    candidates.append((left+right)/2)
    stress, position = max((math.hypot(a+b*z, math.sqrt(3)*c*(1-z*z)), z)
                           for z in candidates)
    value = scale*stress
    if not math.isfinite(value):
        raise ValueError("nominal stress overflow")
    return value, position


def validate(record):
    fields(record, "schema_version screen_id units geometry operation fluid material criteria provenance", "screen")
    if record["schema_version"] != VERSION or record["units"] != UNITS:
        raise ValueError("unsupported version or units")
    text(record["screen_id"], "screen_id")
    geometry, operation = record["geometry"], record["operation"]
    fluid, material, criteria = (record[k] for k in ("fluid", "material", "criteria"))
    fields(geometry, "radius_m root_radius_m blade_count chord_m thickness_m", "geometry")
    fields(operation, "thrust_N rpm available_shaft_power_W", "operation")
    fields(fluid, "density_kg_m3 temperature_K axial_speed_m_s gamma gas_constant_J_kgK", "fluid")
    fields(material, "id model density_kg_m3 youngs_modulus_Pa yield_strength_Pa temperature_min_K temperature_max_K", "material")
    fields(criteria, "safety_factor max_tip_mach max_disk_axial_mach min_slenderness max_deflection_span_fraction", "criteria")
    for name in ("radius_m", "chord_m", "thickness_m"):
        number(geometry[name], name, 1e-6, 1e4)
    number(geometry["root_radius_m"], "root_radius_m", 0, 1e4)
    if geometry["root_radius_m"] >= geometry["radius_m"]:
        raise ValueError("root radius must be below outer radius")
    if type(geometry["blade_count"]) is not int or not 1 <= geometry["blade_count"] <= 64:
        raise ValueError("blade_count must be an integer from 1 to 64")
    number(operation["thrust_N"], "thrust_N", 0, 1e12)
    number(operation["rpm"], "rpm", 0, 1e7)
    number(operation["available_shaft_power_W"], "available_shaft_power_W", 0, 1e15)
    if operation["thrust_N"] > 0 and operation["rpm"] == 0:
        raise ValueError("positive rotor thrust requires nonzero rotation")
    if 0 < operation["thrust_N"] < 1e-9 or 0 < operation["rpm"] < 1e-6:
        raise ValueError("positive thrust/rpm below supported numeric resolution")
    number(fluid["density_kg_m3"], "fluid density", 1e-9, 1e5)
    number(fluid["temperature_K"], "temperature", 1, 1e5)
    number(fluid["axial_speed_m_s"], "axial speed", 0, 1e5)
    number(fluid["gamma"], "gamma", 1, 2, positive=True)
    if fluid["gamma"] == 1:
        raise ValueError("gamma must exceed one")
    number(fluid["gas_constant_J_kgK"], "gas constant", 1, 1e5)
    text(material["id"], "material id")
    if material["model"] != "linear_elastic_isotropic":
        raise ValueError("only isotropic elastic material screening is supported")
    number(material["density_kg_m3"], "material density", 1e-3, 1e9)
    number(material["youngs_modulus_Pa"], "Young modulus", 1, 1e16)
    number(material["yield_strength_Pa"], "yield strength", 1, 1e16)
    for name in ("temperature_min_K", "temperature_max_K"):
        number(material[name], name, 1, 1e5)
    if material["temperature_min_K"] > material["temperature_max_K"]:
        raise ValueError("reversed material temperature domain")
    number(criteria["safety_factor"], "safety factor", 1, 1e6)
    number(criteria["max_tip_mach"], "tip Mach criterion", 0, 1, positive=True)
    number(criteria["max_disk_axial_mach"], "axial Mach domain", 0, .3, positive=True)
    number(criteria["min_slenderness"], "slenderness domain", 5, 1e6)
    number(criteria["max_deflection_span_fraction"], "small deflection domain", 0, .05, positive=True)
    fields(record["provenance"], "geometry loading material fluid rights evidence_class", "provenance")
    for name, value in record["provenance"].items():
        text(value, name)
    if record["provenance"]["evidence_class"] not in ("authored_sensitivity", "sourced_parameterization"):
        raise ValueError("declared sensitivity or sourced parameterization required")
    digest(record)


def screen(record):
    """Screen specified thrust/geometry; neither derive a blade nor qualify a rotor."""
    validate(record)
    g, op, f, m, limits = (record[k] for k in ("geometry", "operation", "fluid", "material", "criteria"))
    radius, root, count, chord, thickness = (g[k] for k in ("radius_m", "root_radius_m", "blade_count", "chord_m", "thickness_m"))
    span, area, section = radius-root, math.pi*radius**2, chord*thickness
    inertia = chord*thickness**3/12
    thrust, forward = op["thrust_N"], f["axial_speed_m_s"]
    omega = op["rpm"]*2*math.pi/60
    # Rationalized positive quadratic root avoids cancellation for small thrust
    # in fast forward flow. hover_speed_sq=T/(2*rho*A).
    hover_speed_sq = thrust/(2*f["density_kg_m3"]*area)
    induced = (2*hover_speed_sq/(math.hypot(forward, 2*math.sqrt(hover_speed_sq))+forward)
               if thrust else 0.)
    disk_speed = forward+induced
    ideal_power = thrust*disk_speed
    sound = math.sqrt(f["gamma"]*f["gas_constant_J_kgK"]*f["temperature_K"])
    tip_speed = omega*radius
    mach = math.hypot(tip_speed, disk_speed)/sound
    shear_force, moment = thrust/count, thrust*span/(2*count)
    centrifugal = m["density_kg_m3"]*omega**2*span*(radius+root)/2
    bending, shear = moment*thickness/(2*inertia), 1.5*shear_force/section
    stress, z = max_von_mises(centrifugal, bending, shear)
    deflection = thrust*span**3/(8*count*m["youngs_modulus_Pa"]*inertia)
    allowable = m["yield_strength_Pa"]/limits["safety_factor"]
    domain_reasons = []
    if not m["temperature_min_K"] <= f["temperature_K"] <= m["temperature_max_K"]:
        domain_reasons.append("material_temperature")
    if span/max(chord, thickness) < limits["min_slenderness"]:
        domain_reasons.append("beam_slenderness")
    if disk_speed/sound > limits["max_disk_axial_mach"]:
        domain_reasons.append("incompressible_axial_flow")
    if deflection/span > limits["max_deflection_span_fraction"]:
        domain_reasons.append("small_deflection")
    tests = {"ideal_disk_power": op["available_shaft_power_W"] >= ideal_power,
             "nominal_static_stress": stress <= allowable,
             "relative_tip_mach": mach <= limits["max_tip_mach"]}
    return {"schema_version": VERSION, "screen_id": record["screen_id"],
            "input_sha256": digest(record), "calculation_sha256": digest({"model": VERSION, "input": record}),
            "implementation_sha256": IMPLEMENTATION_SHA256,
            "evidence_class": record["provenance"]["evidence_class"],
            "status": ("outside_model_domain" if domain_reasons else
                       "passes_declared_screen" if all(tests.values()) else "fails_declared_screen"),
            "domain_reasons": domain_reasons, "declared_checks": tests,
            "material_id": m["id"], "disk_area_m2": area, "span_m": span,
            "blade_mass_kg": count*m["density_kg_m3"]*section*span,
            "full_rotor_assembly_mass_kg": None,
            "assembly_exclusions": ["hub", "retention", "pitch mechanism", "motor", "mount", "balance masses"],
            "ideal_disk": {"induced_speed_m_s": induced, "disk_axial_speed_m_s": disk_speed,
                           "ideal_power_lower_bound_W": ideal_power,
                           "ideal_torque_lower_bound_N_m": ideal_power/omega if omega else None,
                           "propulsive_efficiency": forward/disk_speed if thrust else None,
                           "thrust_residual_N": 2*f["density_kg_m3"]*area*induced*disk_speed-thrust,
                           "power_assessment": ("not_ruled_out_by_ideal_power" if tests["ideal_disk_power"]
                                                else "insufficient_even_for_ideal_disk")},
            "nominal_blade": {"centrifugal_root_stress_Pa": centrifugal,
                              "surface_bending_stress_Pa": bending, "max_transverse_shear_Pa": shear,
                              "max_von_mises_Pa": stress, "max_von_mises_normalized_y": z,
                              "allowable_static_stress_Pa": allowable,
                              "unprestressed_tip_deflection_m": deflection,
                              "deflection_span_fraction": deflection/span,
                              "root_moment_N_m": moment, "root_shear_N": shear_force,
                              "section_second_moment_m4": inertia},
            "kinematics": {"angular_speed_rad_s": omega, "rotational_tip_speed_m_s": tip_speed,
                           "sound_speed_m_s": sound, "ideal_relative_tip_mach": mach},
            "physical_feasibility": "not_established", "flight_authority": "none",
            "limitations": ["Specified thrust is an input; no pitch, airfoil, torque or thrust-capability solution.",
                            "Ideal full disk ignores hub blockage, swirl, profile loss and tip loss.",
                            "Uniform prismatic blades and uniform thrust loading; isotropic nominal static stresses only.",
                            "No centrifugal stiffening, shear deflection, torsion, concentrations, dynamics, fatigue, creep or composites.",
                            "Passing authored inequalities does not establish actual strength, service life or installed-system feasibility."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = screen(json.loads(args.input.read_text()))
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
