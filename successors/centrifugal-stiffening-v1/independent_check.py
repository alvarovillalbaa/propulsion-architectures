"""Independent rotating-cantilever slope BVP with rational remainder bounds.

No finite-element assembly, FE quadrature, primary solver or parent imports.
The declared finite pi token defines the numerical model, not RPM uncertainty.
"""

import argparse
from decimal import Context, Decimal, DivisionByZero, InvalidOperation, Overflow, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN
from fractions import Fraction
from functools import lru_cache
from datetime import datetime, timezone
import hashlib
import json
from math import factorial, lcm
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
SELF = Path(__file__).resolve()
LOADED_SHA256 = hashlib.sha256(SELF.read_bytes()).hexdigest()
PI_TOKEN = "3.1415926535897932384626433832795028841971693993751"
PI = Fraction(PI_TOKEN)
TERM_COUNTS = (16, 24, 32, 40, 48, 64)
REFERENCE_TOLERANCE = Fraction("1e-24")
PRECISION = 100
CONTEXTS = {r: Context(prec=PRECISION, rounding=r, Emin=-999999, Emax=999999,
    capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])
    for r in (ROUND_FLOOR, ROUND_CEILING, ROUND_HALF_EVEN)}
TOKEN = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def number(value):
    if isinstance(value, Fraction):
        return value
    require(isinstance(value, str) and len(value) <= 256 and TOKEN.fullmatch(value), "bounded decimal-string input required")
    d = Decimal(value)
    require(d.is_finite() and (not d or abs(d.adjusted()) <= 100), "unsupported numeric range")
    return Fraction(d)


def text(value, rounding=ROUND_HALF_EVEN):
    value = Fraction(value)
    d = CONTEXTS[rounding].divide(Decimal(value.numerator), Decimal(value.denominator))
    return "0" if not d else str(d)


def pair(bounds):
    return [text(bounds[0], ROUND_FLOOR), text(bounds[1], ROUND_CEILING)]


def guard():
    require(hashlib.sha256(SELF.read_bytes()).hexdigest() == LOADED_SHA256, "loaded independent source drift")


def trim(poly):
    poly = [Fraction(value) for value in poly]
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly or [Fraction(0)]


@lru_cache(maxsize=16)
def integer_poly(poly):
    """One exact common denominator avoids repeated large Fraction GCDs."""
    denominator = 1
    for value in poly:
        denominator = lcm(denominator, value.denominator)
    return denominator, tuple(value.numerator * (denominator // value.denominator) for value in poly)


def add(a, b):
    da, ai = integer_poly(tuple(a))
    db, bi = integer_poly(tuple(b))
    denominator = lcm(da, db)
    return trim([Fraction((ai[k] if k < len(ai) else 0) * (denominator // da)
                         + (bi[k] if k < len(bi) else 0) * (denominator // db), denominator)
                 for k in range(max(len(ai), len(bi)))])


def scale(poly, value):
    return trim([x * value for x in poly])


def multiply(a, b):
    da, ai = integer_poly(tuple(a))
    db, bi = integer_poly(tuple(b))
    result = [0] * (len(ai) + len(bi) - 1)
    for i, x in enumerate(ai):
        for j, y in enumerate(bi):
            result[i + j] += x * y
    return trim([Fraction(value, da * db) for value in result])


def derivative(poly):
    return trim([i * poly[i] for i in range(1, len(poly))])


def integral(poly):
    return trim([Fraction(0)] + [value / (i + 1) for i, value in enumerate(poly)])


def at(poly, point):
    denominator, coefficients = integer_poly(tuple(poly))
    point = Fraction(point)
    p, q = point.numerator, point.denominator
    result, qpower = coefficients[-1], q
    for value in reversed(coefficients[:-1]):
        result = result * p + value * qpower
        qpower *= q
    return Fraction(result, denominator * q ** (len(coefficients) - 1))


def integrated(poly):
    denominator, coefficients = integer_poly(tuple(poly))
    factor = 1
    for i in range(1, len(coefficients) + 1):
        factor = lcm(factor, i)
    numerator = sum(value * (factor // (i + 1)) for i, value in enumerate(coefficients))
    return Fraction(numerator, denominator * factor)


def norm(poly):
    denominator, coefficients = integer_poly(tuple(poly))
    return Fraction(sum(map(abs, coefficients)), denominator)


def tail(magnitude, first, offset, factor=Fraction(1)):
    """Bound sum[m=first,infinity] factor*M^m/(2m+offset)! ."""
    if not factor or not magnitude:
        return Fraction(0)
    ratio = magnitude / ((2 * first + offset + 1) * (2 * first + offset + 2))
    if ratio >= 1:
        return None
    return factor * magnitude ** first / factorial(2 * first + offset) / (1 - ratio)


def _certificate(n, forcing, y, particular, terms, load_scale):
    magnitude, forcing_bound = norm(n), norm(forcing)
    ey, eyd = tail(magnitude, terms, 1), tail(magnitude, terms, 0)
    ep, epd = tail(magnitude, terms, 2, forcing_bound), tail(magnitude, terms, 1, forcing_bound)
    if any(value is None for value in (ey, eyd, ep, epd)):
        return None
    yd, pd = derivative(y), derivative(particular)
    denominator = at(yd, Fraction(1))
    # For physical nonnegative tension, K preserves nonnegativity and Y'(1)>=1.
    require(denominator >= 1, "positive tensile fundamental denominator lost")
    alpha = -at(pd, Fraction(1)) / denominator
    ealpha = (epd + abs(alpha) * eyd) / max(Fraction(1), denominator - eyd)
    theta = add(scale(y, alpha), particular)
    theta_d = derivative(theta)
    etheta = ealpha * norm(y) + (abs(alpha) + ealpha) * ey + ep
    etheta_d = ealpha * norm(yd) + (abs(alpha) + ealpha) * eyd + epd
    eu = etheta
    eb = etheta_d * (2 * norm(theta_d) + etheta_d) / 2
    eg = magnitude * etheta * (2 * norm(theta) + etheta) / 2
    ew = abs(load_scale) * eu
    errors = {"normalized_deflection": eu, "slope_rad": etheta,
              "normalized_curvature": etheta_d, "root_moment_scaled": ealpha,
              "bending_energy_scaled": eb, "geometric_energy_scaled": eg, "load_work_scaled": ew}
    return {"theta": theta, "u": integral(theta), "theta_d": theta_d, "alpha": alpha,
            "errors": errors, "maximum_error": max(errors.values()), "denominator_lower_bound": max(Fraction(1), denominator - eyd)}


def series(n, forcing, load_scale):
    """Volterra/Picard polynomial solution; orders are numbers of retained terms."""
    n, forcing = trim(n), trim(forcing)
    y_term = y = [Fraction(0), Fraction(1)]
    p_term = particular = integral(integral(forcing))
    attempts = []
    for count in range(1, TERM_COUNTS[-1] + 1):
        if count in TERM_COUNTS or n == [0] or forcing == [0]:
            certificate = _certificate(n, forcing, y, particular, count, load_scale)
            success = certificate is not None and certificate["maximum_error"] <= REFERENCE_TOLERANCE
            attempts.append({"terms": count, "tail_contracting": certificate is not None,
                "normalized_max_error_bound": None if certificate is None else text(certificate["maximum_error"], ROUND_CEILING),
                "tolerance_met": success})
            if success:
                return dict(certificate, status="certified_reference", terms=count, attempts=attempts)
        y_term = integral(integral(multiply(n, y_term)))
        p_term = integral(integral(multiply(n, p_term)))
        y, particular = add(y, y_term), add(particular, p_term)
    return {"status": "reference_unresolved", "attempts": attempts}


def parameters(card, case):
    require(isinstance(card, dict) and set(card) == {"schema", "geometry", "material", "criteria"}
            and card["schema"] == "ae03-centrifugal-stiffening-card/1.0.0", "physical card schema differs")
    g, m = card["geometry"], card["material"]
    require(set(g) == {"root_radius_m", "span_m", "chord_m", "thickness_m"}, "geometry fields differ")
    require(set(m) == {"density_kg_m3", "youngs_modulus_Pa", "temperature_K", "provenance", "qualified_allowable_Pa"}
            and m["qualified_allowable_Pa"] is None, "partial material/no-allowable boundary differs")
    require(isinstance(m["provenance"], str) and m["provenance"], "material provenance declaration required")
    criteria = card["criteria"]
    require(isinstance(criteria, dict) and set(criteria) == {"min_slenderness", "max_slope_rad", "max_deflection_span_fraction", "max_normal_strain"}
            and all(number(value) > 0 for value in criteria.values()), "authored applicability declarations required")
    require(set(case) == {"case_id", "load_shape", "total_force_N", "rpm"}
            and isinstance(case["case_id"], str) and case["case_id"], "case fields differ")
    require(case["load_shape"] in ("uniform", "outward_triangular"), "unsupported prescribed load shape")
    r0, length, chord, thickness = (number(g[k]) for k in ("root_radius_m", "span_m", "chord_m", "thickness_m"))
    rho, young, temperature = (number(m[k]) for k in ("density_kg_m3", "youngs_modulus_Pa", "temperature_K"))
    force, rpm = number(case["total_force_N"]), number(case["rpm"])
    require(r0 >= 0 and min(length, chord, thickness, rho, young, temperature) > 0 and min(force, rpm) >= 0,
            "invalid positive physical domain")
    area, inertia = chord * thickness, chord * thickness ** 3 / 12
    rigidity, omega = young * inertia, PI * rpm / 30
    lam = rho * area * omega ** 2 * length ** 4 / rigidity
    hub, load_scale = r0 / length, force * length ** 2 / rigidity
    n = [lam * (hub + Fraction(1, 2)), -lam * hub, -lam / 2]
    forcing = [-load_scale, load_scale] if case["load_shape"] == "uniform" else [-load_scale, 0, load_scale]
    return {"r0": r0, "L": length, "A": area, "I": inertia, "rho": rho, "E": young,
            "EI": rigidity, "omega": omega, "lambda": lam, "F": force, "load_scale": load_scale,
            "n": n, "forcing": forcing}


def around(center, error, factor=Fraction(1)):
    values = (factor * (center - error), factor * (center + error))
    return min(values), max(values)


def reference(card, case):
    """Return rigorous reference intervals at t=j/64, not FE error bounds."""
    guard()
    p = parameters(card, case)
    result = series(p["n"], p["forcing"], p["load_scale"])
    answer = {"schema": "ae03-centrifugal-slope-reference/1.0.0", "case_id": case["case_id"],
        "status": result["status"], "input_sha256": {"card": digest(card), "case": digest(case)},
        "source_sha256": LOADED_SHA256, "method": "exact_rational_Volterra_Picard_slope_BVP",
        "term_attempts": result["attempts"], "normalized_tolerance": "1e-24", "pi_token": PI_TOKEN,
        "physical_validation": False, "qualified_allowable_Pa": None}
    if result["status"] != "certified_reference":
        return answer
    theta, theta_d, displacement = result["theta"], result["theta_d"], result["u"]
    errors = result["errors"]
    answer.update(terms=result["terms"], normalized_max_error_bound=text(result["maximum_error"], ROUND_CEILING),
                  error_bounds={k: text(v, ROUND_CEILING) for k, v in errors.items()},
                  fundamental_denominator_lower_bound=text(result["denominator_lower_bound"], ROUND_FLOOR))
    nodes = []
    for index in range(65):
        t = Fraction(index, 64)
        u, slope, curve = at(displacement, t), at(theta, t), at(theta_d, t)
        ue, se, ce = errors["normalized_deflection"], errors["slope_rad"], errors["normalized_curvature"]
        if index == 0:
            u = slope = ue = se = Fraction(0)
        if index == 64:
            curve = ce = Fraction(0)
        nodes.append({"index": index, "normalized_span": text(t), "radius_m": text(p["r0"] + p["L"] * t),
            "deflection_m": pair(around(u, ue, p["L"])), "slope_rad": pair(around(slope, se)),
            "curvature_per_m": pair(around(curve, ce, 1 / p["L"])),
            "point_deflection_m": text(p["L"] * u), "point_slope_rad": text(slope),
            "point_curvature_per_m": text(curve / p["L"])})
    energy_scale = p["EI"] / p["L"]
    ub = integrated(multiply(theta_d, theta_d)) / 2
    ug = integrated(multiply(p["n"], multiply(theta, theta))) / 2
    shape = [Fraction(1)] if case["load_shape"] == "uniform" else [Fraction(0), Fraction(2)]
    work = p["load_scale"] * integrated(multiply(shape, displacement))
    restoring = integrated(multiply(p["n"], theta))
    external = p["F"] * p["L"] * (Fraction(1, 2) if case["load_shape"] == "uniform" else Fraction(2, 3))
    root_moment = around(result["alpha"], errors["root_moment_scaled"], energy_scale)
    restoring_bounds = around(restoring, norm(p["n"]) * errors["slope_rad"], energy_scale)
    energies = {"bending_energy_J": around(ub, errors["bending_energy_scaled"], energy_scale),
                "geometric_energy_J": around(ug, errors["geometric_energy_scaled"], energy_scale),
                "load_work_J": around(work, errors["load_work_scaled"], energy_scale)}
    energy_residual = (energies["load_work_J"][0] - 2 * (energies["bending_energy_J"][1] + energies["geometric_energy_J"][1]),
                       energies["load_work_J"][1] - 2 * (energies["bending_energy_J"][0] + energies["geometric_energy_J"][0]))
    moment_residual = root_moment[0] - external + restoring_bounds[0], root_moment[1] - external + restoring_bounds[1]
    require(energy_residual[0] <= 0 <= energy_residual[1], "reference work-energy enclosure lost exact identity")
    require(moment_residual[0] <= 0 <= moment_residual[1], "reference reaction-moment enclosure lost exact identity")
    answer.update(nodes=nodes, tip_deflection_m=nodes[-1]["deflection_m"], tip_slope_rad=nodes[-1]["slope_rad"],
        root_axial_force_N=pair((p["EI"] / p["L"] ** 2 * p["n"][0],) * 2),
        root_reaction_force_N=pair((-p["F"],) * 2), root_bending_moment_N_m=pair(root_moment),
        root_reaction_moment_N_m=pair((-root_moment[1], -root_moment[0])),
        applied_root_load_moment_N_m=pair((external,) * 2), centrifugal_restoring_moment_N_m=pair(restoring_bounds),
        moment_balance_residual_N_m=pair(moment_residual), work_energy_residual_J=pair(energy_residual),
        **{key: pair(value) for key, value in energies.items()},
        normalization_scales={"deflection_m": text(p["F"] * p["L"] ** 3 / p["EI"]),
            "slope_rad": text(p["load_scale"]), "root_moment_N_m": text(p["F"] * p["L"]),
            "curvature_per_m": text(p["F"] * p["L"] / p["EI"]),
            "energy_J": text(p["F"] ** 2 * p["L"] ** 3 / p["EI"])},
        limits=["Rigorous numerical intervals for the declared uniform straight tensile static model only.",
                "Finite-element agreement gates are separate and are not physical error bounds.",
                "No measured load, aeroelastic feedback, dynamics, allowable, fatigue, rotor or aircraft qualification."])
    guard()
    return answer


PROFILE_TOLERANCE = Fraction("1e-30")
MESHES = (16, 32, 64)
STUDY_ID = "AE03-centrifugal-stiffening-v1"
MANDATORY = {"mechanics.py", "tests/test_mechanics.py", "independent_check.py", "study.py",
             "card.json", "matrix.json", "protocol.json", "source-contract.json", "reference.md", "README.md"}


def decoded_pair(value):
    require(isinstance(value, list) and len(value) == 2, "interval pair required")
    lo, hi = map(number, value)
    require(lo <= hi, "inverted numerical interval")
    return lo, hi


class Audit:
    def __init__(self):
        self.comparisons = 0

    def require(self, value, label):
        self.comparisons += 1
        if not value:
            raise AssertionError(label)

    def near(self, actual, expected, scale_value, label, tolerance=PROFILE_TOLERANCE):
        a = number(actual)
        self.require(abs(a - expected) <= tolerance * abs(scale_value) if scale_value else a == expected, label)

    def flag(self, actual, expected, label):
        self.require(type(actual) is bool and actual is bool(expected), label)


def extrema(poly):
    """Candidate locations for a declared cubic FE field, not a continuum bound."""
    d = derivative(poly)
    points = {Fraction(0), Fraction(1)}
    if len(d) == 2 and d[1]:
        roots = [-d[0] / d[1]]
    elif len(d) == 3 and d[2]:
        discriminant = d[1] ** 2 - 4 * d[2] * d[0]
        roots = []
        if discriminant >= 0:
            context = CONTEXTS[ROUND_HALF_EVEN]
            square = Fraction(context.sqrt(context.divide(Decimal(discriminant.numerator), Decimal(discriminant.denominator))))
            roots = [(-d[1] - square) / (2 * d[2]), (-d[1] + square) / (2 * d[2])]
    else:
        roots = []
    points.update(value for value in roots if 0 < value < 1)
    return sorted(points)


def scaled_distance(actual, bounds, scale_value):
    lo, hi = decoded_pair(bounds)
    difference = max(Fraction(0), lo - number(actual), number(actual) - hi)
    require(scale_value > 0 or difference == 0, "nonzero response with zero transverse scale")
    return difference / scale_value if scale_value else Fraction(0)


def check_result(card, case, result, elements, ref, protocol, audit, expected_source=None):
    p = parameters(card, case)
    force, length, rigidity = p["F"], p["L"], p["EI"]
    ws, ss, ks, ms = force * length ** 3 / rigidity, p["load_scale"], force * length / rigidity, force * length
    es = force ** 2 * length ** 3 / rigidity
    audit.require(result["schema"] == "ae03-centrifugal-stiffening/1.0.0" and result["case_id"] == case["case_id"]
                  and type(result["elements"]) is int and result["elements"] == elements, "primary case/mesh identity")
    if expected_source is not None:
        audit.require(result["source_sha256"] == expected_source, "actual mechanics implementation pin")
    audit.require(result["input_sha256"] == {"card": digest(card), "case": digest(case), "elements": digest(elements)}, "complete primary semantic input pins")
    audit.require(result["numerics"]["precision"] == 50 and result["numerics"]["pi_token"] == PI_TOKEN,
                  "declared50 arithmetic and finite pi")
    audit.require(result["numerics"]["method"] == "cubic_Hermite_Ritz_banded_LDLT"
                  and result["numerics"]["polynomial_integration"] == "analytical formulas rounded in private Decimal50",
                  "declared primary numerical method")
    for key, expected in (("omega_rad_s", p["omega"]), ("dimensionless_rotation_lambda", p["lambda"]),
                          ("blade_mass_kg", p["rho"] * p["A"] * length)):
        audit.near(result[key], expected, abs(expected), "resolved material/rotation quantity " + key)
    audit.require(result["qualified_allowable_Pa"] is None and result["fatigue_damage"] is None
                  and result["life"] is None and result["physical_validation"] is False, "no qualified strength/life/physical claim")
    nodes, fields = result["nodes"], result["element_fields"]
    audit.require(len(nodes) == elements + 1 and len(fields) == elements and 64 % elements == 0, "all scheduled nodes and elements retained")
    maxima = {"displacement": Fraction(0), "slope": Fraction(0), "curvature": Fraction(0)}
    for i, node in enumerate(nodes):
        audit.require(type(node["index"]) is int and node["index"] == i, "ordered full node profile")
        audit.near(node["normalized_span"], Fraction(i, elements), Fraction(1), "node normalized coordinate")
        audit.near(node["radius_m"], p["r0"] + length * Fraction(i, elements), length, "node physical radius")
        if i == 0:
            audit.require(number(node["deflection_m"]) == number(node["slope_rad"]) == 0 and node["curvature_inboard_per_m"] is None,
                          "clamped root and absent inboard side")
        if i == elements:
            audit.require(node["curvature_outboard_per_m"] is None, "absent tip outboard side")
        if ref is not None:
            exact = ref["nodes"][i * (64 // elements)]
            maxima["displacement"] = max(maxima["displacement"], scaled_distance(node["deflection_m"], exact["deflection_m"], ws))
            maxima["slope"] = max(maxima["slope"], scaled_distance(node["slope_rad"], exact["slope_rad"], ss))
            for side in ("curvature_inboard_per_m", "curvature_outboard_per_m"):
                if node[side] is not None:
                    maxima["curvature"] = max(maxima["curvature"], scaled_distance(node[side], exact["curvature_per_m"], ks))
    for key in ("tip_deflection_m", "tip_slope_rad"):
        audit.near(result[key], number(nodes[-1]["deflection_m" if key == "tip_deflection_m" else "slope_rad"]), ws if key == "tip_deflection_m" else ss, "tip summary/profile mirror")
    h = Fraction(1, elements)
    ub = ug = work = restoring = Fraction(0)
    weak_residual = [Fraction(0)] * (2 * (elements + 1))
    maximum_w = maximum_slope = maximum_stress = Fraction(0)
    axial_scale = rigidity / length ** 2
    stress_scale = max(Fraction(1), abs(axial_scale * p["n"][0] / p["A"]) + force * length * number(card["geometry"]["thickness_m"]) / (2 * p["I"]))
    for i, field in enumerate(fields):
        audit.require(type(field["index"]) is int and field["index"] == i, "ordered full element profile")
        start = i * h
        u0, u1 = number(nodes[i]["deflection_m"]) / length, number(nodes[i + 1]["deflection_m"]) / length
        s0, s1 = number(nodes[i]["slope_rad"]), number(nodes[i + 1]["slope_rad"])
        curve = [u0, h * s0, -3 * u0 - 2 * h * s0 + 3 * u1 - h * s1, 2 * u0 + h * s0 - 2 * u1 + h * s1]
        first, second = derivative(curve), derivative(derivative(curve))
        n = [p["n"][0] + p["n"][1] * start + p["n"][2] * start ** 2,
             (p["n"][1] + 2 * p["n"][2] * start) * h, p["n"][2] * h ** 2]
        load = [Fraction(1)] if case["load_shape"] == "uniform" else [2 * start, 2 * h]
        ub += rigidity / (2 * length * h ** 3) * integrated(multiply(second, second))
        ug += rigidity / (2 * length * h) * integrated(multiply(n, multiply(first, first)))
        work += force * length * h * integrated(multiply(load, curve))
        restoring += rigidity / length * integrated(multiply(n, first))
        # Test the reported interpolant against each local virtual displacement.
        # This integrates a returned field; it builds no stiffness matrix/solver.
        basis = ([1, 0, -3, 2], [0, h, -2 * h, h], [0, 0, 3, -2], [0, 0, -h, h])
        for j, test in enumerate(basis):
            value = integrated(multiply(second, derivative(derivative(test)))) / h ** 3
            value += integrated(multiply(n, multiply(first, derivative(test)))) / h
            value -= p["load_scale"] * h * integrated(multiply(load, test))
            weak_residual[2 * i + j] += value
        audit.require(len(field["curvature_endpoints_per_m"]) == len(field["axial_force_endpoints_N"]) == 2, "both element-side limits retained")
        for side, xi in enumerate((Fraction(0), Fraction(1))):
            expected_curve = at(second, xi) / (h ** 2 * length)
            expected_n = axial_scale * at(n, xi)
            audit.near(field["curvature_endpoints_per_m"][side], expected_curve, ks, "declared FE curvature reconstructed from nodes")
            audit.near(field["axial_force_endpoints_N"][side], expected_n, max(Fraction(1), axial_scale * p["n"][0]), "centrifugal force endpoint")
            mirror = nodes[i]["curvature_outboard_per_m"] if side == 0 else nodes[i + 1]["curvature_inboard_per_m"]
            audit.near(mirror, expected_curve, ks, "one-sided node curvature mirror")
        if i == elements - 1:
            audit.require(number(field["axial_force_endpoints_N"][1]) == 0, "factorized free-tip axial force exactly zero")
        expected_candidates = []
        for surface in (-1, 1):
            stress = add(scale(n, axial_scale / p["A"]), scale(second,
                surface * p["E"] * number(card["geometry"]["thickness_m"]) / (2 * h ** 2 * length)))
            for xi in extrema(stress):
                value = at(stress, xi)
                expected_candidates.append((surface, xi, value))
                maximum_stress = max(maximum_stress, abs(value))
        actual_candidates = field["normal_stress_candidates"]
        audit.require(len(actual_candidates) == len(expected_candidates), "all FE surface endpoints/interior vertices")
        for item, (surface, xi, stress) in zip(actual_candidates, expected_candidates):
            audit.require(type(item["surface_normalized_y"]) is int and item["surface_normalized_y"] == surface, "fixed signed FE surface")
            audit.near(item["local_coordinate"], xi, Fraction(1), "stress stationary-coordinate candidate")
            audit.near(item["radius_m"], p["r0"] + length * (start + h * xi), length, "stress candidate physical radius")
            audit.near(item["normal_stress_Pa"], stress, stress_scale, "nominal FE stress from axial force and curvature")
        maximum_w = max(maximum_w, *(abs(length * at(curve, xi)) for xi in extrema(curve)))
        maximum_slope = max(maximum_slope, *(abs(at(first, xi) / h) for xi in extrema(first)))
    for key, expected in (("bending_energy_J", ub), ("geometric_energy_J", ug), ("load_work_J", work)):
        audit.near(result[key], expected, es, "reported FE polynomial integral " + key)
    audit.near(result["centrifugal_restoring_moment_N_m"], restoring, ms, "reported FE restoring moment from profile")
    external = force * length * (Fraction(1, 2) if case["load_shape"] == "uniform" else Fraction(2, 3))
    audit.near(result["applied_root_load_moment_N_m"], external, ms, "applied load moment")
    nr = axial_scale * p["n"][0]
    audit.near(result["root_axial_force_N"], nr, max(Fraction(1), nr), "root centrifugal axial force")
    audit.near(result["root_reaction_force_N"], -force, force, "support-force sign and balance", number(protocol["primary_residual_gates"]["force_reaction_residual_over_F"]))
    reaction = number(result["root_reaction_moment_N_m"])
    audit.near(result["root_reaction_force_N"], rigidity / length ** 2 * weak_residual[0], force,
               "support force from independent weak test of returned field")
    audit.near(result["root_reaction_moment_N_m"], rigidity / length * weak_residual[1], ms,
               "support moment from independent weak test of returned field")
    bending = -reaction * number(card["geometry"]["thickness_m"]) / (2 * p["I"])
    recovered = [nr / p["A"] - bending, nr / p["A"] + bending]
    audit.require(len(result["reaction_recovered_root_surface_normal_stress_Pa"]) == 2, "both reaction-recovered root surfaces")
    for actual, expected in zip(result["reaction_recovered_root_surface_normal_stress_Pa"], recovered):
        audit.near(actual, expected, stress_scale, "reaction-recovered stress distinct from FE curvature stress")
    audit.near(result["maximum_abs_FE_normal_stress_Pa"], maximum_stress, stress_scale, "whole-element FE maximum stress")
    measures = {"slenderness": length / max(number(card["geometry"]["chord_m"]), number(card["geometry"]["thickness_m"])),
        "max_abs_slope_rad": maximum_slope, "max_abs_deflection_span_fraction": maximum_w / length,
        "max_abs_linearized_normal_strain": max(maximum_stress, *(abs(v) for v in recovered)) / p["E"]}
    for key, expected in measures.items():
        audit.near(result["domain_measures"][key], expected, max(Fraction(1), abs(expected)), "FE applicability measure " + key)
    criteria = card["criteria"]
    checks = {"slenderness": number(result["domain_measures"]["slenderness"]) >= number(criteria["min_slenderness"]),
        "small_slope": number(result["domain_measures"]["max_abs_slope_rad"]) <= number(criteria["max_slope_rad"]),
        "small_deflection": number(result["domain_measures"]["max_abs_deflection_span_fraction"]) <= number(criteria["max_deflection_span_fraction"]),
        "small_normal_strain": number(result["domain_measures"]["max_abs_linearized_normal_strain"]) <= number(criteria["max_normal_strain"])}
    for key, expected in checks.items():
        audit.flag(result["domain_checks"][key], expected, "declared FE-domain flag " + key)
    audit.require(result["status"] == ("within_authored_1D_domain" if all(checks.values()) else "outside_authored_1D_domain"), "FE-domain classification is not physical qualification")
    ub0, ug0, w0 = (number(result[k]) for k in ("bending_energy_J", "geometric_energy_J", "load_work_J"))
    gate_energy = number(protocol["discrete_energy_relative_gate"])
    audit.require(abs(w0 - 2 * (ub0 + ug0)) <= gate_energy * max(Fraction(1), abs(w0), 2 * abs(ub0 + ug0)), "discrete work-energy arithmetic gate")
    audit.near(result["work_energy_residual_J"], w0 - 2 * (ub0 + ug0), max(Fraction(1), abs(w0)), "energy residual packet coherence")
    force_residual = number(result["root_reaction_force_N"]) + force
    moment_residual = -reaction - number(result["applied_root_load_moment_N_m"]) + number(result["centrifugal_restoring_moment_N_m"])
    audit.near(result["force_reaction_residual_N"], force_residual, force, "force residual packet coherence")
    audit.near(result["moment_balance_residual_N_m"], moment_residual, ms, "moment residual packet coherence")
    audit.require(abs(moment_residual) <= number(protocol["primary_residual_gates"]["moment_balance_residual_over_FL"]) * ms if ms else moment_residual == 0, "global load-minus-prestress moment gate")
    audit.require(0 <= number(result["free_dof_residual_dimensionless"]) <= number(protocol["primary_residual_gates"]["free_dof_residual_over_force_scale"]) * ss, "declared free-DOF arithmetic residual")
    field_residual = max((abs(value) for value in weak_residual[2:]), default=Fraction(0))
    audit.require(field_residual <= number(protocol["primary_residual_gates"]["free_dof_residual_over_force_scale"]) * ss,
                  "independent weak residual of all returned free generalized fields")
    audit.near(result["free_dof_residual_dimensionless"], field_residual, ss,
               "free-DOF residual packet coherence at declared profile arithmetic support")
    if ref is not None:
        maxima["root_reaction_moment"] = scaled_distance(result["root_reaction_moment_N_m"], ref["root_reaction_moment_N_m"], ms)
        maxima["energy"] = max(scaled_distance(result[key], ref[key], es) for key in ("bending_energy_J", "geometric_energy_J", "load_work_J"))
        if elements == 64:
            for key, value in maxima.items():
                audit.require(value <= number(protocol["finest_mesh_scaled_comparison_gates"][key]), "finest FE/continuum comparison " + key)
    return {"elements": elements, "field_structure_and_arithmetic": "passed", "scaled_continuum_errors": {k: text(v, ROUND_CEILING) for k, v in maxima.items()},
            "independent_returned_field_weak_residual": text(field_residual, ROUND_CEILING),
            "continuum_gates_applied": elements == 64 and ref is not None, "domain_status": result["status"]}


def ratio(value):
    value = Fraction(value)
    return {"numerator": str(value.numerator), "denominator": str(value.denominator)}


def subset(actual, expected, audit, label):
    """Exact discrete metadata comparison, including bool/int distinctions."""
    if isinstance(expected, dict):
        audit.require(isinstance(actual, dict) and set(expected) <= set(actual), label + " keys")
        for key, value in expected.items():
            subset(actual[key], value, audit, label + "/" + key)
    elif isinstance(expected, list):
        audit.require(isinstance(actual, list) and len(actual) == len(expected), label + " denominator")
        for i, value in enumerate(expected):
            subset(actual[i], value, audit, label + "/" + str(i))
    else:
        audit.require(type(actual) is type(expected) and actual == expected, label)


def residual_packet(value, scale_value, tolerance):
    value, scale_value, tolerance = abs(value), abs(scale_value), number(tolerance)
    return {"absolute_residual": ratio(value), "scale": ratio(scale_value),
        "normalized_residual": ratio(value / scale_value) if scale_value else None,
        "gate": str(tolerance), "passed": value <= tolerance * scale_value if scale_value else value == 0}


def row_gates(card, case, result, protocol):
    p = parameters(card, case)
    ub, ug, work = (number(result[key]) for key in ("bending_energy_J", "geometric_energy_J", "load_work_J"))
    gates = protocol["primary_residual_gates"]
    checks = {"work_energy": residual_packet(work - 2 * (ub + ug), max(Fraction(1), abs(work), 2 * abs(ub + ug)), protocol["discrete_energy_relative_gate"]),
        "free_dof": residual_packet(number(result["free_dof_residual_dimensionless"]), p["load_scale"], gates["free_dof_residual_over_force_scale"]),
        "force_reaction": residual_packet(number(result["force_reaction_residual_N"]), p["F"], gates["force_reaction_residual_over_F"]),
        "moment_balance": residual_packet(number(result["moment_balance_residual_N_m"]), p["F"] * p["L"], gates["moment_balance_residual_over_FL"])}
    exact = {"root_deflection_zero": number(result["nodes"][0]["deflection_m"]) == 0,
        "root_slope_zero": number(result["nodes"][0]["slope_rad"]) == 0,
        "free_tip_axial_force_zero": number(result["element_fields"][-1]["axial_force_endpoints_N"][-1]) == 0}
    if p["F"] == 0:
        exact["zero_force_response"] = all(number(result[key]) == 0 for key in ("tip_deflection_m", "tip_slope_rad",
            "root_reaction_force_N", "root_reaction_moment_N_m", "bending_energy_J", "geometric_energy_J", "load_work_J"))
    return {"passed": all(check["passed"] for check in checks.values()) and all(exact.values()),
            "relative_checks": checks, "exact_checks": exact}


def validate_slots(study, cases, audit):
    rows = study["primary_results"]
    expected = [(case["case_id"], n) for case in cases for n in MESHES]
    audit.require(isinstance(rows, list) and len(rows) == len(expected), "complete eighteen solve slots")
    audit.require(all(isinstance(row, dict) and type(row.get("elements")) is int for row in rows), "typed mesh identities")
    audit.require([(row["case_id"], row["elements"]) for row in rows] == expected, "exact unique ordered case-by-mesh matrix")
    comparisons = study["case_comparisons"]
    audit.require(isinstance(comparisons, list) and [row["case_id"] for row in comparisons] == [case["case_id"] for case in cases],
                  "complete unique ordered six-case comparisons")
    return rows, comparisons


def work_gate(first, second, increasing, tolerance):
    a, b = number(first), number(second)
    violation = max(Fraction(0), a - b if increasing else b - a)
    return {**residual_packet(violation, max(Fraction(1), abs(a), abs(b)), tolerance),
        "direction": "nondecreasing" if increasing else "nonincreasing", "first": first, "second": second}


def compare_case(card, case, cases, parents, lookup, protocol, previous_support, actual, audit):
    rows = [lookup[(case["case_id"], n)] for n in MESHES]
    expected = {"case_id": case["case_id"], "load_shape": case["load_shape"], "rpm": case["rpm"],
        "status": "unavailable", "numerical_support": False, "mesh_refinement_differences": None,
        "nested_work_gates": None, "zero_speed_parent_parity": None, "speed_work_gates": None,
        "rotation_vs_zero_rpm64": None}
    if all(row["status"] == "computed" for row in rows):
        data = [row["result"] for row in rows]
        p = parameters(card, case)
        scales = {"tip_deflection_m": p["F"] * p["L"] ** 3 / p["EI"], "tip_slope_rad": p["load_scale"],
                  "root_reaction_moment_N_m": p["F"] * p["L"], "load_work_J": p["F"] ** 2 * p["L"] ** 3 / p["EI"]}
        expected["mesh_refinement_differences"] = {}
        for j, (a, b) in enumerate(zip(MESHES, MESHES[1:])):
            expected["mesh_refinement_differences"][str(a) + "_to_" + str(b)] = {
                key: {"signed_difference": ratio(number(data[j + 1][key]) - number(data[j][key])),
                      "scaled_absolute_difference": ratio(abs(number(data[j + 1][key]) - number(data[j][key])) / scale_value) if scale_value else None}
                for key, scale_value in scales.items()}
        expected["nested_work_gates"] = [work_gate(data[j]["load_work_J"], data[j + 1]["load_work_J"], True,
            protocol["primary_residual_gates"]["nested_compliance_relative_roundoff"]) for j in range(2)]
        matched = [c for c in cases if c["load_shape"] == case["load_shape"]]
        at_speed = next(j for j, c in enumerate(matched) if c["case_id"] == case["case_id"])
        zero_id, previous_id = matched[0]["case_id"], matched[max(0, at_speed - 1)]["case_id"]
        referenced = {case["case_id"], zero_id, previous_id}
        supported = all(lookup[(identity, n)]["status"] == "computed" and row_gates(card,
            next(c for c in cases if c["case_id"] == identity), lookup[(identity, n)]["result"], protocol)["passed"]
            for identity in referenced for n in MESHES)
        if number(case["rpm"]) == 0:
            parent = parents["nasa_uniform" if case["load_shape"] == "uniform" else "nasa_triangular"]
            tip = parent["result"]["interfaces"][-1]
            values = {"tip_deflection_m": tip["deflection_m"], "tip_slope_rad": tip["slope_rad"],
                "root_reaction_force_N": parent["result"]["root_transverse_force_N"],
                "root_reaction_moment_N_m": parent["result"]["root_bending_moment_N_m"]}
            checks = []
            for n, result in zip(MESHES, data):
                fields = {}
                for key, value in values.items():
                    a, b = number(result[key]), Fraction(str(value))
                    if key.startswith("root_reaction"):
                        a, b = abs(a), abs(b)
                    fields[key] = residual_packet(a - b, abs(b), protocol["parent_zero_speed_relative_gate"])
                checks.append({"elements": n, "status": "passed" if all(c["passed"] for c in fields.values()) else "failed",
                    "fields": fields, "parent_case": parent["case"], "parent_input_rpm_preserved": parent["input"]["rpm"]})
            expected["zero_speed_parent_parity"] = checks
        if all(lookup[(previous_id, n)]["status"] == "computed" for n in MESHES):
            expected["speed_work_gates"] = [work_gate(lookup[(previous_id, n)]["result"]["load_work_J"], result["load_work_J"], False,
                protocol["primary_residual_gates"]["speed_compliance_relative_roundoff"]) for n, result in zip(MESHES, data)]
        if lookup[(zero_id, 64)]["status"] == "computed":
            zero = lookup[(zero_id, 64)]["result"]
            expected["rotation_vs_zero_rpm64"] = {key: {"signed_difference": ratio(number(data[-1][key]) - number(zero[key])),
                "ratio_to_zero_rpm": ratio(number(data[-1][key]) / number(zero[key])) if number(zero[key]) else None}
                for key in ("tip_deflection_m", "tip_slope_rad", "load_work_J", "maximum_abs_FE_normal_stress_Pa")}
        supported = supported and expected["speed_work_gates"] is not None
        supported = supported and all(g["passed"] for g in expected["nested_work_gates"] + (expected["speed_work_gates"] or []))
        supported = supported and all(previous_support[identity] for identity in referenced if identity != case["case_id"] and identity in previous_support)
        if expected["zero_speed_parent_parity"] is not None:
            supported = supported and all(c["status"] == "passed" for c in expected["zero_speed_parent_parity"])
        expected.update(numerical_support=supported, status="available" if supported else "available_descriptive_only")
    subset(actual, expected, audit, "case comparison " + case["case_id"])
    return expected


def audit(study, inputs):
    """Audit immutable data; one independent continuum reference per case."""
    guard()
    check = Audit()
    card, cases, protocol = inputs["card"], inputs["cases"], inputs["protocol"]
    require(number(protocol["reported_FE_profile_coherence_gate"]) == PROFILE_TOLERANCE, "fixed profile arithmetic support differs")
    rows, comparisons = validate_slots(study, cases, check)
    subset(study, {"schema": "ae03-centrifugal-stiffening-study/1.0.0", "study_id": STUDY_ID,
        "source_freeze_sha256": inputs["freeze_sha256"], "source_files_sha256": inputs["source_files_sha256"],
        "input_raw_sha256": inputs["input_raw_sha256"], "parent_files_sha256": inputs["parent_files_sha256"],
        "scheduled_cases": 6, "scheduled_primary_solves": 18, "attempted_primary_solves": 18,
        "independent_continuum_assessment": "separate_pending", "new_measurements": 0, "physical_feasibility": "not_established",
        "flight_authority": "none", "qualified_allowable_Pa": None, "fatigue_damage": None, "life": None,
        "evidence_class": "authored_mechanism_sensitivity"}, check, "study source/claim boundary")
    references, reports, issues = [], [], []
    lookup = {(row["case_id"], row["elements"]): row for row in rows}
    for case in cases:
        ref = None
        try:
            candidate = reference(card, case)
            references.append(candidate)
            if candidate["status"] == "certified_reference":
                ref = candidate
            else:
                issues.append({"case_id": case["case_id"], "scope": "continuum_reference", "error": "reference_unresolved"})
        except Exception as exc:
            references.append({"case_id": case["case_id"], "status": "reference_error", "error": {"class": type(exc).__name__, "reason": str(exc)}})
            issues.append({"case_id": case["case_id"], "scope": "continuum_reference", "error": str(exc)})
        for n in MESHES:
            row = lookup[(case["case_id"], n)]
            report = {"case_id": case["case_id"], "elements": n, "primary_status": row.get("status")}
            try:
                check.require(row["status"] in ("computed", "error"), "known primary outcome type")
                if row["status"] == "error":
                    check.require(isinstance(row.get("error"), dict) and isinstance(row["error"].get("class"), str)
                                  and isinstance(row["error"].get("reason"), str), "retained typed original error")
                    report.update(status="retained_primary_error", original_error=row["error"])
                    issues.append({"case_id": case["case_id"], "elements": n, "scope": "primary_error", "error": row["error"]})
                else:
                    subset(row["numerical_gates"], row_gates(card, case, row["result"], protocol), check, "row gate metadata")
                    report.update(check_result(card, case, row["result"], n, ref, protocol, check,
                                               inputs["source_files_sha256"]["mechanics.py"]), status="verified")
            except Exception as exc:
                report.update(status="denied", error={"class": type(exc).__name__, "reason": str(exc)})
                issues.append({"case_id": case["case_id"], "elements": n, "scope": "primary_field_or_metadata", "error": str(exc)})
            reports.append(report)
    comparison_reports, support = [], {}
    expected_failures = [row["case_id"] + ":" + str(row["elements"]) for row in rows
                         if row["status"] == "error" or not row.get("numerical_gates", {}).get("passed", False)]
    for case, actual in zip(cases, comparisons):
        try:
            expected = compare_case(card, case, cases, inputs["parents"], lookup, protocol, support, actual, check)
            support[case["case_id"]] = expected["numerical_support"]
            if expected["status"] != "available" or expected["speed_work_gates"] is None:
                expected_failures.append(case["case_id"] + ":comparison_unavailable")
            comparison_reports.append({"case_id": case["case_id"], "status": "verified", "numerical_support": expected["numerical_support"]})
        except Exception as exc:
            support[case["case_id"]] = False
            comparison_reports.append({"case_id": case["case_id"], "status": "denied", "error": {"class": type(exc).__name__, "reason": str(exc)}})
            issues.append({"case_id": case["case_id"], "scope": "comparison_metadata", "error": str(exc)})
    try:
        subset(study, {"primary_gate_failures": expected_failures,
            "status": "retained_errors_or_primary_gate_failures" if expected_failures else "complete_primary_assessment",
            "outside_domain_mesh_outcomes": sum(row["status"] == "computed" and row["result"]["status"] == "outside_authored_1D_domain" for row in rows)}, check,
            "complete outcome summary")
    except Exception as exc:
        issues.append({"scope": "summary_metadata", "error": str(exc)})
    if expected_failures:
        issues.append({"scope": "primary_numerical_assessment", "retained_failure_count": len(expected_failures)})
    guard()
    return {"schema": "ae03-centrifugal-independent-assessment/1.0.0", "study_id": STUDY_ID,
        "status": "PASS" if not issues else "retained_errors_or_denied_assessment", "source_sha256": LOADED_SHA256,
        "source_freeze_sha256": inputs["freeze_sha256"], "study_raw_sha256": inputs["study_sha256"],
        "capture_claim_sha256": inputs["claim_sha256"], "source_files_sha256": inputs["source_files_sha256"],
        "input_raw_sha256": inputs["input_raw_sha256"], "parent_files_sha256": inputs["parent_files_sha256"],
        "scheduled_primary_solves": 18, "audited_primary_slots": len(reports), "case_comparisons": comparison_reports,
        "primary_field_audits": reports, "continuum_references": references, "comparisons": check.comparisons, "errors": issues,
        "profile_arithmetic_support": "1e-30", "zero_force_rule": "exact zero transverse response; axial prestress remains",
        "normalization": protocol["normalization"], "reference_intervals_are": "Numerical continuum-model enclosures only",
        "profile_check_is": "Independent integration of returned Hermite fields and virtual tests; no FE assembly or second FE solve",
        "physical_validation": False, "qualified_allowable_Pa": None, "fatigue_damage": None, "life": None,
        "new_measurements": 0, "flight_authority": "none"}


import math as _intake_math


def _intake_sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _intake_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)

    result = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    pending = [result]
    while pending:
        value = pending.pop()
        if isinstance(value, float):
            require(_intake_math.isfinite(value), "nonfinite decoded JSON number")
        elif isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    return result


def _intake_read(root, name, maximum=16 * 1024 * 1024):
    require(isinstance(name, str) and name and "\\" not in name
            and not Path(name).is_absolute()
            and all(part not in {"", ".", ".."} for part in name.split("/")),
            "confined relative file name required")
    current = root
    for part in name.split("/"):
        current = current / part
        require(not current.is_symlink(), "symlink input refused: " + name)
    require(current.is_file() and current.resolve().is_relative_to(root),
            "regular root-confined input required: " + name)
    require(current.stat().st_size <= maximum, "input byte bound exceeded: " + name)
    raw = current.read_bytes()
    require(len(raw) <= maximum, "input grew beyond byte bound: " + name)
    return raw


def intake(freeze_sha256, study_sha256, source_root):
    """Verify externally pinned first bytes and source closure, returning data.

    This reads only confined files. It never loads the primary or parent code,
    authorizes a new capture, changes a claim, or grants physical validity.
    """
    for expected in (freeze_sha256, study_sha256):
        require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected),
                "external raw SHA256 required")
    repo = Path(source_root)
    require(repo.is_dir() and not repo.is_symlink(), "explicit regular repository root required")
    repo = repo.resolve()
    stage_name = "successors/centrifugal-stiffening-v1"
    stage = repo / stage_name
    require(not (repo / "successors").is_symlink() and not stage.is_symlink()
            and stage.resolve() == HERE.resolve(), "source root does not name this independent stage")
    stage = stage.resolve()
    raw_freeze = _intake_read(stage, "freeze.json")
    require(_intake_sha(raw_freeze) == freeze_sha256, "external source-freeze digest differs")
    freeze = _intake_json(raw_freeze)
    study_id = "AE03-centrifugal-stiffening-v1"
    mandatory = {"mechanics.py", "tests/test_mechanics.py", "independent_check.py", "study.py",
                 "card.json", "matrix.json", "protocol.json", "source-contract.json", "reference.md", "README.md"}
    source_files = freeze.get("files")
    require(freeze.get("study_id") == study_id and isinstance(source_files, dict)
            and set(source_files) == mandatory, "exact ten-file scientific source freeze required")
    source_raw = {}
    for name, expected in source_files.items():
        require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected),
                "malformed frozen source digest")
        source_raw[name] = _intake_read(stage, name)
        require(_intake_sha(source_raw[name]) == expected, "frozen source/input changed: " + name)
    require(source_files["independent_check.py"] == LOADED_SHA256
            and _intake_sha(SELF.read_bytes()) == LOADED_SHA256,
            "loaded independent implementation differs from freeze/current bytes")
    card, matrix, protocol, contract = (_intake_json(source_raw[name]) for name in
                                      ("card.json", "matrix.json", "protocol.json", "source-contract.json"))
    raw_hashes = {name: source_files[name] for name in ("card.json", "matrix.json", "protocol.json", "source-contract.json")}
    require(contract.get("schema") == "ae03-centrifugal-source-contract/1.0.0"
            and contract.get("study_id") == study_id and contract.get("control_authority") == "none"
            and contract.get("card_sha256") == raw_hashes["card.json"], "source contract/card identity differs")
    pins = contract.get("parent_files_sha256")
    require(isinstance(pins, dict) and len(pins) == 15, "all fifteen parent byte pins required")
    parent_raw, total = {}, 0
    for name, expected in sorted(pins.items()):
        require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected), "malformed parent digest")
        raw = _intake_read(repo, name)
        total += len(raw)
        require(total <= 32 * 1024 * 1024, "parent closure exceeds byte bound")
        require(_intake_sha(raw) == expected, "parent byte pin differs: " + name)
        parent_raw[name] = raw
    parent_stage = "successors/spanwise-blade-v1"
    parent_freeze_path = parent_stage + "/freeze.json"
    parent_study_path = parent_stage + "/results/diagnostic.json"
    require(contract.get("parent_stage") == parent_stage
            and contract.get("parent_freeze_path") == parent_freeze_path
            and contract.get("parent_study_path") == parent_study_path,
            "parent source roles differ")
    require(parent_freeze_path in parent_raw and parent_study_path in parent_raw,
            "parent freeze/first diagnostic pins required")
    parent_freeze = _intake_json(parent_raw[parent_freeze_path])
    parent_study = _intake_json(parent_raw[parent_study_path])
    closure = parent_freeze.get("source_sha256")
    require(isinstance(closure, dict) and len(closure) == 13
            and {**closure, parent_freeze_path: pins[parent_freeze_path],
                 parent_study_path: pins[parent_study_path]} == pins,
            "parent closure disagrees with thirteen-file source freeze")
    require(parent_study.get("freeze_sha256") == pins[parent_freeze_path], "parent study/freeze binding differs")
    rows = parent_study.get("rows")
    require(isinstance(rows, list) and all(isinstance(row, dict) and isinstance(row.get("case"), str) for row in rows)
            and len({row["case"] for row in rows}) == len(rows), "unique named parent rows required")
    lookup = {row["case"]: row for row in rows}
    row_pins = contract.get("source_parent_case_sha256")
    require(isinstance(row_pins, dict) and set(row_pins) == {"nasa_uniform", "nasa_triangular"},
            "exact two complete parent row bindings required")
    require(all(name in lookup and digest(lookup[name]) == expected for name, expected in row_pins.items()),
            "parent full-wrapper canonical pin differs")
    require(contract.get("material_row_case") == "nasa_uniform", "material source role differs")
    material = lookup["nasa_uniform"]["result"]["materials"][0]
    require(digest(material) == contract.get("material_canonical_sha256"), "material canonical source pin differs")
    require(card.get("schema") == "ae03-centrifugal-stiffening-card/1.0.0"
            and card["material"]["qualified_allowable_Pa"] is None
            and material["qualified_allowable_stress_Pa"] is None, "partial material applicability differs")
    for key in ("density_kg_m3", "youngs_modulus_Pa"):
        require(card["material"][key] == str(material[key]), "recorded material decimal rendering differs: " + key)
    require(card["material"]["temperature_K"] == str(lookup["nasa_uniform"]["input"]["material_temperature_K"]),
            "source material temperature differs")
    for name in row_pins:
        parent = lookup[name]
        require(len(parent["input"]["segments"]) == 1, "matched single-section source required")
        segment = parent["input"]["segments"][0]
        geometry = card["geometry"]
        require(number(geometry["root_radius_m"]) == Fraction(str(segment["r_inner_m"]))
                and number(geometry["span_m"]) == Fraction(str(segment["r_outer_m"])) - Fraction(str(segment["r_inner_m"]))
                and number(geometry["chord_m"]) == Fraction(str(segment["chord_m"]))
                and number(geometry["thickness_m"]) == Fraction(str(segment["thickness_m"])),
                "source/card geometry differs")
    expected_cases = [{"case_id": "nasa6061-" + shape + "-rpm" + rpm,
                       "load_shape": shape, "rpm": rpm, "total_force_N": "50"}
                      for shape in ("uniform", "outward_triangular") for rpm in ("0", "1500", "3000")]
    require(matrix.get("schema") == "ae03-centrifugal-stiffening-matrix/1.0.0"
            and protocol.get("schema") == "ae03-centrifugal-stiffening-protocol/1.0.0"
            and matrix.get("study_id") == protocol.get("study_id") == study_id, "registered study identity differs")
    require(matrix.get("cases") == expected_cases and matrix.get("elements") == [16, 32, 64]
            and matrix.get("scheduled_cases") == protocol.get("scheduled_cases") == 6
            and matrix.get("scheduled_primary_solves") == protocol.get("scheduled_primary_solves") == 18
            and protocol.get("elements") == [16, 32, 64]
            and protocol.get("load_shapes") == ["uniform", "outward_triangular"]
            and protocol.get("rpm_values") == ["0", "1500", "3000"], "exact six/eighteen matrix roles differ")
    require(all(value.get("card_sha256") == raw_hashes["card.json"]
                and value.get("source_contract_sha256") == raw_hashes["source-contract.json"]
                for value in (matrix, protocol)), "matrix/protocol raw input pins differ")
    require(protocol.get("reported_FE_profile_coherence_gate") == "1e-30", "prospective profile coherence gate differs")
    claim_raw = _intake_read(stage, "results/capture-claim.json", 64 * 1024)
    claim = _intake_json(claim_raw)
    bindings = {"study_id": study_id, "source_freeze_sha256": freeze_sha256,
                "source_files_sha256": source_files, "input_raw_sha256": raw_hashes, "parent_files_sha256": pins}
    require(claim.get("status") == "started" and all(claim.get(key) == value for key, value in bindings.items()),
            "exclusive first-attempt claim/source/input bindings differ")
    require(isinstance(claim.get("created_at"), str) and claim["created_at"], "claim creation instant required")
    instant = datetime.fromisoformat(claim["created_at"])
    require(instant.tzinfo is not None and instant.utcoffset() is not None, "claim creation instant must be aware")
    runtime = claim.get("runtime")
    require(isinstance(runtime, dict) and all(isinstance(runtime.get(key), str) and runtime[key]
            for key in ("python", "implementation")), "claim runtime identity required")
    raw_study = _intake_read(stage, "results/study.json", 4 * 1024 * 1024)
    require(_intake_sha(raw_study) == study_sha256, "external first study raw digest differs")
    study = _intake_json(raw_study)
    require(study.get("schema") == "ae03-centrifugal-stiffening-study/1.0.0"
            and all(study.get(key) == value for key, value in bindings.items()), "first study/source/input identity differs")
    return study, {"card": card, "cases": expected_cases, "protocol": protocol,
                   "parents": {name: lookup[name] for name in row_pins}, "source_files_sha256": source_files,
                   "freeze_sha256": freeze_sha256, "input_raw_sha256": raw_hashes,
                   "parent_files_sha256": pins, "study_sha256": study_sha256,
                   "claim_sha256": _intake_sha(claim_raw)}


def self_test():
    """Authored algebra and constant-tension controls; no registered input read."""
    checks = 0
    def check(value):
        nonlocal checks
        require(value, "authored independent check " + str(checks + 1))
        checks += 1
    f = Fraction(1)
    uniform = series([Fraction(0)], [-f, f], f)
    check(uniform["status"] == "certified_reference")
    check(at(uniform["u"], Fraction(1)) == Fraction(1, 8))
    check(at(uniform["theta"], Fraction(1)) == Fraction(1, 6))
    check(uniform["alpha"] == Fraction(1, 2))
    triangular = series([Fraction(0)], [-f, 0, f], f)
    check(at(triangular["u"], Fraction(1)) == Fraction(11, 60))
    check(at(triangular["theta"], Fraction(1)) == Fraction(1, 4))
    check(triangular["alpha"] == Fraction(2, 3))
    check(at(triangular["theta_d"], Fraction(1)) == 0)
    positive = series([Fraction(4)], [Fraction(-1)], Fraction(1))
    check(positive["status"] == "certified_reference")
    context = Context(prec=150)
    e2 = Fraction(context.exp(Decimal(2)))
    cosh = (e2 + 1 / e2) / 2
    tanh = (e2 - 1 / e2) / (e2 + 1 / e2)
    exact_tip = (1 - tanh / 2) / 4
    midpoint = at(positive["u"], Fraction(1))
    check(abs(midpoint - exact_tip) <= positive["errors"]["normalized_deflection"])
    check(abs(at(positive["theta"], Fraction(1)) - (1 - 1 / cosh) / 4) <= positive["errors"]["slope_rad"])
    check(positive["maximum_error"] <= REFERENCE_TOLERANCE)
    check(at(positive["theta"], Fraction(0)) == 0)
    check(at(positive["theta_d"], Fraction(1)) == 0)
    zero = series([Fraction(4)], [Fraction(0)], Fraction(0))
    check(zero["theta"] == [0] and zero["u"] == [0])
    check(tail(Fraction(1), 16, 0) > 0)
    check(tail(Fraction(100000), 16, 0) is None)
    check(integrated(multiply([Fraction(0), Fraction(1)], [Fraction(0), Fraction(1)])) == Fraction(1, 3))
    check(PI == Fraction(PI_TOKEN))
    exact_theta = [Fraction(0), Fraction(1), Fraction(-1), Fraction(1, 3)]
    n = [Fraction(1), Fraction(0), Fraction(-1)]
    manufactured_force = add(derivative(derivative(exact_theta)), scale(multiply(n, exact_theta), -1))
    manufactured = series(n, manufactured_force, Fraction(1))
    check(manufactured["status"] == "certified_reference")
    check(abs(manufactured["alpha"] - 1) <= manufactured["errors"]["root_moment_scaled"])
    for point in (Fraction(0), Fraction(1, 3), Fraction(1, 2), Fraction(1)):
        check(abs(at(manufactured["theta"], point) - at(exact_theta, point)) <= manufactured["errors"]["slope_rad"])
        check(abs(at(manufactured["u"], point) - at(integral(exact_theta), point)) <= manufactured["errors"]["normalized_deflection"])
        check(abs(at(manufactured["theta_d"], point) - at(derivative(exact_theta), point)) <= manufactured["errors"]["normalized_curvature"])
    check(at(integral(exact_theta), Fraction(1)) == Fraction(1, 4))
    a, b = [Fraction(1, 7), Fraction(2, 9), Fraction(-3, 11)], [Fraction(-2, 5), Fraction(1, 13)]
    direct = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            direct[i + j] += x * y
    check(multiply(a, b) == trim(direct))
    check(integrated(a) == sum((v / (i + 1) for i, v in enumerate(a)), Fraction(0)))
    for point in (Fraction(-1, 3), Fraction(0), Fraction(2, 3), Fraction(1)):
        direct_value = sum((v * point ** i for i, v in enumerate(a)), Fraction(0))
        check(at(a, point) == direct_value)
    # Pure metadata fixtures exercise the full matrix denominator, not physics.
    cases = [{"case_id": "authored-slot-" + str(i)} for i in range(6)]
    slots = {"primary_results": [{"case_id": case["case_id"], "elements": n} for case in cases for n in MESHES],
             "case_comparisons": [{"case_id": case["case_id"]} for case in cases]}
    validate_slots(slots, cases, Audit())
    check(True)
    for mutation in ("missing_mesh", "swapped_case", "boolean_mesh", "missing_comparison"):
        changed = json.loads(json.dumps(slots))
        if mutation == "missing_mesh":
            changed["primary_results"].pop()
        elif mutation == "swapped_case":
            changed["primary_results"][0]["case_id"] = "authored-other-case"
        elif mutation == "boolean_mesh":
            changed["primary_results"][0]["elements"] = True
        else:
            changed["case_comparisons"].pop()
        try:
            validate_slots(changed, cases, Audit())
        except AssertionError:
            check(True)
        else:
            check(False)
    for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":1e999}'):
        try:
            _intake_json(raw)
        except ValueError:
            check(True)
        else:
            check(False)
    try:
        subset({"passed": 1}, {"passed": True}, Audit(), "authored boolean metadata")
    except AssertionError:
        check(True)
    else:
        check(False)
    return {"status": "PASS", "authored_checks": checks, "registered_cases_solved": 0,
            "method": "rational_Volterra_Picard_with_factorial_geometric_tail_bounds"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--expected-report-sha256")
    args = parser.parse_args(argv)
    claimed = False
    output = HERE / "results/independent.json"
    claim_path = HERE / "results/independent-claim.json"
    failure_path = HERE / "results/independent-failure.json"
    try:
        if args.self_test:
            require(all(value is None for value in (args.freeze_sha256, args.study_sha256,
                    args.source_root, args.expected_report_sha256)), "self-test reads no registered inputs")
            print(json.dumps(self_test(), sort_keys=True))
            return 0
        require(args.source_root is not None, "explicit --source-root required")
        if args.capture:
            require(args.expected_report_sha256 is None, "no pre-existing report pin on first capture")
            require(not any(path.exists() or path.is_symlink() for path in (output, claim_path, failure_path)),
                    "independent first-attempt claim/report/failure already exists")
        else:
            require(output.is_file() and not output.is_symlink() and not failure_path.exists(),
                    "no full first independent report; unknown failure cannot restart")
        study, inputs = intake(args.freeze_sha256, args.study_sha256, args.source_root)
        own_bindings = {"study_id": STUDY_ID, "source_sha256": LOADED_SHA256,
            "source_freeze_sha256": args.freeze_sha256, "study_raw_sha256": args.study_sha256,
            "primary_capture_claim_sha256": inputs["claim_sha256"]}
        if args.capture:
            with claim_path.open("xb") as stream:
                stream.write(canonical({**own_bindings, "status": "started",
                    "created_at": datetime.now(timezone.utc).isoformat()}) + b"\n")
            claimed = True
        else:
            own_claim = _intake_json(_intake_read(HERE, "results/independent-claim.json", 64 * 1024))
            require(own_claim.get("status") == "started" and all(own_claim.get(key) == value for key, value in own_bindings.items()),
                    "independent claim/source/first-study differs")
        result = audit(study, inputs)
        raw = canonical(result) + b"\n"
        require(len(raw) <= 2 * 1024 * 1024, "independent report exceeds bounded2MiB budget")
        guard()
        if args.capture:
            with output.open("xb") as stream:
                stream.write(raw)
        else:
            stored = _intake_read(HERE, "results/independent.json", 2 * 1024 * 1024)
            if args.expected_report_sha256 is not None:
                require(re.fullmatch(r"[0-9a-f]{64}", args.expected_report_sha256)
                        and _intake_sha(stored) == args.expected_report_sha256, "external first report pin differs")
            require(stored == raw, "independent replay differs from exact first report bytes")
        print(json.dumps({"status": result["status"], "report_raw_sha256": _intake_sha(raw),
            "bytes": len(raw), "comparisons": result["comparisons"], "audited_primary_slots": result["audited_primary_slots"],
            "references": len(result["continuum_references"]), "errors": len(result["errors"])}, sort_keys=True))
        return 0 if result["status"] == "PASS" else 1
    except Exception as exc:
        error = {"schema": "ae03-centrifugal-independent-failure/1.0.0", "study_id": STUDY_ID,
            "status": "retained_independent_failure", "source_sha256": LOADED_SHA256,
            "source_freeze_sha256": args.freeze_sha256, "study_raw_sha256": args.study_sha256,
            "error": {"class": type(exc).__name__, "reason": str(exc)}, "new_measurements": 0}
        if claimed:
            with failure_path.open("xb") as stream:
                stream.write(canonical(error) + b"\n")
        print(json.dumps(error, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
