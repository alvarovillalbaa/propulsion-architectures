"""Small out-of-plane static bending with undeformed centrifugal prestress.

Cubic Hermite Ritz elements, analytical polynomial integral formulas and a
private Decimal50 banded LDLT solve. No old solver or material API is imported.
Finite-element field extrema are numerical estimates, not continuum bounds.
"""

from decimal import Context, Decimal, DivisionByZero, InvalidOperation, Overflow, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path


VERSION = "1.0.0"
HERE = Path(__file__).resolve()
SOURCE_SHA256 = hashlib.sha256(HERE.read_bytes()).hexdigest()
PRECISION = 50
CONTEXT = Context(prec=PRECISION, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                  traps=[InvalidOperation, DivisionByZero, Overflow])
PI_TOKEN = "3.1415926535897932384626433832795028841971693993751"
ZERO, ONE = Decimal(0), Decimal(1)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(token, lower, upper):
    require(isinstance(token, str) and 0 < len(token) <= 256, "bounded decimal string required")
    try:
        value = Decimal(token)
    except InvalidOperation as exc:
        raise ValueError("finite decimal required") from exc
    require(value.is_finite() and (not value or abs(value.adjusted()) <= 200), "finite numerical range required")
    require(Decimal(str(lower)) <= value <= Decimal(str(upper)), "number outside supported range")
    return value


def fields(value, expected):
    require(isinstance(value, dict) and set(value) == set(expected.split()), "record fields differ")


def validate(card, case, elements):
    fields(card, "schema geometry material criteria")
    require(card["schema"] == "ae03-centrifugal-stiffening-card/1.0.0", "unsupported physical card schema")
    geometry, material, criteria = card["geometry"], card["material"], card["criteria"]
    fields(geometry, "root_radius_m span_m chord_m thickness_m")
    fields(material, "density_kg_m3 youngs_modulus_Pa temperature_K provenance qualified_allowable_Pa")
    fields(criteria, "min_slenderness max_slope_rad max_deflection_span_fraction max_normal_strain")
    fields(case, "case_id load_shape total_force_N rpm")
    require(isinstance(case["case_id"], str) and 0 < len(case["case_id"]) <= 256, "case identity required")
    require(case["load_shape"] in ("uniform", "outward_triangular"), "unsupported authored load shape")
    require(type(elements) is int and 1 <= elements <= 256 and not elements & (elements-1), "power-of-two mesh1..256 required")
    require(material["qualified_allowable_Pa"] is None, "no qualified strength is admitted")
    require(isinstance(material["provenance"], str) and 0 < len(material["provenance"]) <= 4096, "material provenance declaration required")
    parsed = {"r0": number(geometry["root_radius_m"], 0, 100), "L": number(geometry["span_m"], "1e-4", 100),
        "chord": number(geometry["chord_m"], "1e-6", 10), "thickness": number(geometry["thickness_m"], "1e-6", 10),
        "rho": number(material["density_kg_m3"], 1, 50000), "E": number(material["youngs_modulus_Pa"], "1e6", "1e13"),
        "temperature": number(material["temperature_K"], 1, 2000), "F": number(case["total_force_N"], 0, "1e8"),
        "rpm": number(case["rpm"], 0, 20000)}
    parsed["criteria"] = {"min_slenderness": number(criteria["min_slenderness"], 1, 10000),
        "max_slope_rad": number(criteria["max_slope_rad"], "1e-12", ".1"),
        "max_deflection_span_fraction": number(criteria["max_deflection_span_fraction"], "1e-12", ".05"),
        "max_normal_strain": number(criteria["max_normal_strain"], "1e-12", ".01")}
    return parsed


def derivative(poly):
    return [poly[i]*i for i in range(1, len(poly))] or [ZERO]


def multiply(a, b):
    answer = [ZERO]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            answer[i+j] += x*y
    return answer


def integrate(poly):
    return sum((x/Decimal(i+1) for i, x in enumerate(poly)), ZERO)


def at(poly, x):
    result = ZERO
    for coefficient in reversed(poly):
        result = result*x+coefficient
    return result


def roots(poly):
    """Real roots of a degree<=2 polynomial using a stable quadratic formula."""
    p = list(poly)+[ZERO]*(3-len(poly))
    c, b, a = p[:3]
    if not a:
        return [] if not b else [-c/b]
    discriminant = b*b-4*a*c
    if discriminant < 0:
        return []
    root = discriminant.sqrt()
    q = -(b+(root if b >= 0 else -root))/2
    return [-b/(2*a)] if not q else [q/a, c/q]


def candidates(poly):
    return sorted({ZERO, ONE, *(r for r in roots(derivative(poly)) if ZERO < r < ONE)})


def band_add(matrix, i, j, value):
    if j > i:
        i, j = j, i
    matrix[i][j] = matrix[i].get(j, ZERO)+value


def band_value(matrix, i, j):
    return matrix[max(i, j)].get(min(i, j), ZERO)


def band_product(matrix, vector, index):
    return sum((band_value(matrix, index, j)*vector[j]
                for j in range(max(0, index-3), min(len(vector), index+4))), ZERO)


def quadratic(matrix, vector):
    return sum((value*vector[i]*vector[j]*(1 if i == j else 2)
                for i, row in enumerate(matrix) for j, value in row.items()), ZERO)


def ldlt(matrix, force):
    """Root u/theta fixed zero; half-bandwidth3, storage and operations O(n)."""
    size = len(force)
    diagonal, lower = [ZERO]*size, [{} for _ in range(size)]
    for i in range(2, size):
        diagonal[i] = band_value(matrix, i, i)-sum((v*v*diagonal[k] for k, v in lower[i].items()), ZERO)
        if diagonal[i] <= 0:
            raise ArithmeticError("nonpositive Ritz stiffness pivot")
        for j in range(i+1, min(size, i+4)):
            cross = sum((lower[j].get(k, ZERO)*lower[i].get(k, ZERO)*diagonal[k]
                         for k in range(max(2, j-3), i)), ZERO)
            lower[j][i] = (band_value(matrix, j, i)-cross)/diagonal[i]
    forward, answer = [ZERO]*size, [ZERO]*size
    for i in range(2, size):
        forward[i] = force[i]-sum((v*forward[j] for j, v in lower[i].items()), ZERO)
    for i in reversed(range(2, size)):
        answer[i] = forward[i]/diagonal[i]-sum((lower[j].get(i, ZERO)*answer[j]
                                               for j in range(i+1, min(size, i+4))), ZERO)
    return answer


def solve(card, case, elements):
    """Return one prescribed-load static Ritz approximation, including all extrema."""
    require(hashlib.sha256(HERE.read_bytes()).hexdigest() == SOURCE_SHA256, "loaded mechanics source drift")
    with localcontext(CONTEXT):
        p = validate(card, case, elements)
        L, E, rho, r0 = (p[k] for k in ("L", "E", "rho", "r0"))
        area = p["chord"]*p["thickness"]
        inertia = p["chord"]*p["thickness"]**3/12
        rigidity = E*inertia
        omega = p["rpm"]*2*Decimal(PI_TOKEN)/60
        mass_per_length = rho*area
        lam = mass_per_length*omega**2*L**4/rigidity
        hub = r0/L
        h = ONE/elements
        force_scale = p["F"]*L**2/rigidity
        size = 2*(elements+1)
        bending, geometric = ([{} for _ in range(size)] for _ in range(2))
        force, local_data = [ZERO]*size, []
        shapes = [[ONE, ZERO, Decimal(-3), Decimal(2)],
                  [ZERO, h, -2*h, h], [ZERO, ZERO, Decimal(3), Decimal(-2)],
                  [ZERO, ZERO, -h, h]]
        first = [[v/h for v in derivative(shape)] for shape in shapes]
        second = [[v/h for v in derivative(shape)] for shape in first]
        for element in range(elements):
            start = Decimal(element)/elements
            n = [lam*(1-start)*(2*hub+1+start)/2, -lam*(hub+start)*h, -lam*h*h/2]
            load = [force_scale] if case["load_shape"] == "uniform" else [2*force_scale*start, 2*force_scale*h]
            dofs = [2*element+i for i in range(4)]
            for i in range(4):
                force[dofs[i]] += h*integrate(multiply(shapes[i], load))
                for j in range(i+1):
                    band_add(bending, dofs[i], dofs[j], h*integrate(multiply(second[i], second[j])))
                    band_add(geometric, dofs[i], dofs[j], h*integrate(multiply(n, multiply(first[i], first[j]))))
            local_data.append((start, n))
        stiffness = [{j: value+geometric[i].get(j, ZERO) for j, value in row.items()} for i, row in enumerate(bending)]
        u = ldlt(stiffness, force)
        work = rigidity/L*sum((a*b for a, b in zip(force, u)), ZERO)
        ub = rigidity/L*quadratic(bending, u)/2
        ug = rigidity/L*quadratic(geometric, u)/2
        reactions = [rigidity/L**2*(band_product(stiffness, u, 0)-force[0]),
                     rigidity/L*(band_product(stiffness, u, 1)-force[1])]
        residual = max((abs(band_product(stiffness, u, i)-force[i]) for i in range(2, size)), default=ZERO)
        nodes = [{"index": i, "normalized_span": Decimal(i)/elements, "radius_m": r0+L*Decimal(i)/elements,
                  "deflection_m": L*u[2*i], "slope_rad": u[2*i+1],
                  "curvature_inboard_per_m": None, "curvature_outboard_per_m": None} for i in range(elements+1)]
        maximum_w = maximum_slope = maximum_stress = ZERO
        rows = []
        restoring_moment = ZERO
        def axial(t):
            # Factorized outboard mass integral preserves the exact free-tip
            # identity and avoids subtraction of nearly equal squared radii.
            return mass_per_length*omega**2*L**2*(1-t)*(2*hub+1+t)/2
        for element, (start, n) in enumerate(local_data):
            values = u[2*element:2*element+4]
            field = [sum((values[i]*shapes[i][k] for i in range(4)), ZERO) for k in range(4)]
            slope = [v/h for v in derivative(field)]
            curvature = [v/(h*L) for v in derivative(slope)]
            restoring_moment += rigidity/L*h*integrate(multiply(n, slope))
            normal = [v*rigidity/L**2 for v in n]
            samples = []
            for z in (-1, 1):
                stress = [v/area for v in normal]
                for k, value in enumerate(curvature):
                    stress[k] += z*E*p["thickness"]*value/2
                for xi in candidates(stress):
                    value = axial(start+h*xi)/area+z*E*p["thickness"]*at(curvature, xi)/2
                    samples.append({"surface_normalized_y": z, "local_coordinate": xi,
                                    "radius_m": r0+L*(start+h*xi), "normal_stress_Pa": value})
                    maximum_stress = max(maximum_stress, abs(value))
            maximum_w = max(maximum_w, *(abs(L*at(field, xi)) for xi in candidates(field)))
            maximum_slope = max(maximum_slope, *(abs(at(slope, xi)) for xi in candidates(slope)))
            nodes[element]["curvature_outboard_per_m"] = at(curvature, ZERO)
            nodes[element+1]["curvature_inboard_per_m"] = at(curvature, ONE)
            rows.append({"index": element, "curvature_endpoints_per_m": [at(curvature, ZERO), at(curvature, ONE)],
                         "axial_force_endpoints_N": [axial(start), axial(start+h)], "normal_stress_candidates": samples})
        root_axial = axial(ZERO)
        applied_moment = p["F"]*L*(ONE/2 if case["load_shape"] == "uniform" else Decimal(2)/3)
        root_bending = -reactions[1]*p["thickness"]/(2*inertia)
        recovered_root_stress = [root_axial/area-root_bending, root_axial/area+root_bending]
        max_strain = max(maximum_stress, *(abs(v) for v in recovered_root_stress))/E
        measures = {"slenderness": L/max(p["chord"], p["thickness"]), "max_abs_slope_rad": maximum_slope,
                    "max_abs_deflection_span_fraction": maximum_w/L, "max_abs_linearized_normal_strain": max_strain}
        tests = {"slenderness": measures["slenderness"] >= p["criteria"]["min_slenderness"],
                 "small_slope": maximum_slope <= p["criteria"]["max_slope_rad"],
                 "small_deflection": maximum_w/L <= p["criteria"]["max_deflection_span_fraction"],
                 "small_normal_strain": max_strain <= p["criteria"]["max_normal_strain"]}
        result = {"schema": "ae03-centrifugal-stiffening/"+VERSION, "case_id": case["case_id"], "elements": elements,
            "status": "within_authored_1D_domain" if all(tests.values()) else "outside_authored_1D_domain",
            "source_sha256": SOURCE_SHA256, "input_sha256": {"card": digest(card), "case": digest(case), "elements": digest(elements)},
            "numerics": {"precision": PRECISION, "method": "cubic_Hermite_Ritz_banded_LDLT", "polynomial_integration": "analytical formulas rounded in private Decimal50", "pi_token": PI_TOKEN},
            "omega_rad_s": omega, "dimensionless_rotation_lambda": lam, "blade_mass_kg": mass_per_length*L,
            "tip_deflection_m": L*u[-2], "tip_slope_rad": u[-1], "root_axial_force_N": root_axial,
            "root_reaction_force_N": reactions[0], "root_reaction_moment_N_m": reactions[1],
            "applied_root_load_moment_N_m": applied_moment, "centrifugal_restoring_moment_N_m": restoring_moment,
            "moment_balance_residual_N_m": -reactions[1]-applied_moment+restoring_moment,
            "reaction_recovered_root_surface_normal_stress_Pa": recovered_root_stress,
            "maximum_abs_FE_normal_stress_Pa": maximum_stress, "bending_energy_J": ub, "geometric_energy_J": ug,
            "load_work_J": work, "work_energy_residual_J": work-2*(ub+ug),
            "free_dof_residual_dimensionless": residual, "force_reaction_residual_N": reactions[0]+p["F"],
            "nodes": nodes, "element_fields": rows, "domain_measures": measures, "domain_checks": tests,
            "qualified_allowable_Pa": None, "fatigue_damage": None, "life": None, "physical_validation": False,
            "limits": ["Straight uniform radial blade; out-of-plane small flap only; undeformed centrifugal prestress and prescribed transverse load.",
                       "FE curvature has distinct element-side traces; root reaction moment is separately recovered from equilibrium.",
                       "Reported field extrema are numerical FE estimates, not rigorous continuum stress or displacement bounds.",
                       "No axial-stretch update, shear deformation, torsion, in-plane/Coriolis coupling, dynamics, aerodynamic feedback, qualified strength or fatigue life."]}
        def encoded(value):
            if isinstance(value, Decimal):
                return "0" if not value else str(value)
            if isinstance(value, dict):
                return {k: encoded(v) for k, v in value.items()}
            if isinstance(value, list):
                return [encoded(v) for v in value]
            return value
        return encoded(result)
