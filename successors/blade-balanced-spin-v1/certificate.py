"""Certified first flap frequency at common steady spin."""

from decimal import Context, Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as Q
from itertools import combinations, zip_longest
from math import comb, isqrt


def add(a, b):
    return [x + y for x, y in zip_longest(a, b, fillvalue=0)]


def scaled(a, scale):
    return [x * scale for x in a]


def primitive(coefficients):
    return [Q(0), *(Q(c, i) for i, c in enumerate(coefficients, 1))]


def value(coefficients, x):
    result = Q(0)
    for c in reversed(coefficients):
        result = result * x + c
    return result


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def antiderivative_above(coefficients, b, known_at_b):
    result = scaled(primitive(coefficients), -1)
    result[0] = known_at_b - value(result, b)
    return result


def density_and_tension(profile, eta):
    outboard = Q(0)
    cells = []
    for a, b, density in reversed(profile):
        tension = antiderivative_above([density * eta, density], b, outboard)
        cells.append((a, b, density, tension))
        outboard = value(tension, a)
    return list(reversed(cells))


def basis(degree):
    return [[(-1)**(n - i) * comb(n, i) * comb(n + i, i) for i in range(n + 1)]
            for n in range(degree + 1)]


def power_moments(cells, degree):
    mass = [Q(0)] * (degree + 1)
    tension = mass.copy()
    for a, b, density, axial in cells:
        powers = [(b**j - a**j) / j for j in range(1, degree + 4)]
        for i in range(degree + 1):
            mass[i] += density * powers[i]
            tension[i] += dot(axial, powers[i:i + 3])
    return mass, tension


def projected_matrices(polynomials, cells, multiply):
    degree = len(polynomials) - 1
    mass, axial = power_moments(cells, 2 * (degree + 2))
    slopes = [primitive(p) for p in polynomials]
    deflections = [primitive(p) for p in slopes]

    def gram(fields, weights):
        matrix = [[Q(0)] * len(fields) for _ in fields]
        for i, first in enumerate(fields):
            for j, second in enumerate(fields[:i + 1]):
                poly = multiply(first, second)
                matrix[i][j] = matrix[j][i] = dot(poly, weights[:len(poly)])
        return matrix

    return gram(deflections, mass), gram(slopes, axial)


def curvature_trial(plan, spectral, polynomials, matrices, degree, k):
    """Generate a trial. Its accuracy is immaterial to certificate validity."""
    size = degree + 1
    mass, geometric = matrices
    with localcontext(Context(prec=plan["trial_decimal_precision"], rounding=ROUND_HALF_EVEN)):
        md = [[spectral.dec(x) for x in row[:size]] for row in mass[:size]]
        stiff = [[spectral.dec(k * geometric[i][j] + (Q(1, 2*i + 1) if i == j else 0))
                  for j in range(size)] for i in range(size)]
        factor = spectral.cholesky(stiff)
        vector = [Decimal(1)] + [Decimal(0)] * degree
        for _ in range(plan["trial_iterations"]):
            rhs = spectral.forward(factor, [dot(row, vector) for row in md])
            sol = vector.copy()
            for i in reversed(range(size)):
                sol[i] = (rhs[i] - sum(factor[j][i] * sol[j] for j in range(i + 1, size))) / factor[i][i]
            norm = max(map(abs, sol))
            vector = [v / norm for v in sol]
        units = plan["trial_rounding_units"]
        integer_coefficients = [int((x * units).to_integral_value()) for x in vector]
    return [Q(sum(integer_coefficients[i] * polynomials[i][j] for i in range(j, size)), units)
            for j in range(size)]


def exact_trial(cells, g, multiply):
    slope = primitive(g)
    deflection = primitive(slope)
    moment = shear = centrifugal = Q(0)
    p = b_energy = z = Q(0)
    residual = [Q(0)] * 3
    fields = []
    for a, b, density, tension in reversed(cells):
        force = scaled(deflection, density)
        first = antiderivative_above(force, b, shear)
        mass_field = antiderivative_above(first, b, moment)
        geometric_field = antiderivative_above(multiply(tension, slope), b, centrifugal)
        moment = value(mass_field, a)
        shear = value(first, a)
        centrifugal = value(geometric_field, a)
        # Every residual piece has degree at most len(g) + 3.
        powers = [(b**j - a**j) / j for j in range(1, 2 * len(g) + 8)]
        mass_product = multiply(g, mass_field)
        geometric_product = multiply(g, geometric_field)
        b_energy += dot(mass_product, powers[:len(mass_product)])
        z += dot(geometric_product, powers[:len(geometric_product)])
        curvature_square = multiply(g, g)
        p += dot(curvature_square, powers[:len(curvature_square)])
        fields.append((mass_field, geometric_field, powers))

    for mass_field, geometric_field, powers in fields:
        r0 = add(scaled(mass_field, p), scaled(g, -b_energy))
        r1 = add(scaled(mass_field, z), scaled(geometric_field, -b_energy))
        for term, (left, right, multiplicity) in enumerate(((r0, r0, 1), (r0, r1, 2), (r1, r1, 1))):
            product = multiply(left, right)
            residual[term] += multiplicity * dot(product, powers[:len(product)])
    q0, q1, q2 = residual
    if not (p > 0 and b_energy > 0 and z >= 0 and q0 >= 0 and q2 >= 0 and q1*q1 <= 4*q0*q2):
        raise ValueError("invalid positive form or residual")
    return {"curvature": g, "bending": p, "geometric": z, "mass": b_energy,
            "residual_squared": residual}


def k_interval(a_rpm, b_rpm, pi, factor):
    return [(a_rpm * pi[0] / 30)**2 / factor, (b_rpm * pi[1] / 30)**2 / factor]


def ritz(row, k):
    return (row["bending"] + k * row["geometric"]) / row["mass"]


def band_defect(row, k_bounds, beta):
    lo, hi = k_bounds
    gap = row["mass"] - beta * (row["bending"] + hi * row["geometric"])
    if gap <= 0:
        return None
    return max(value(row["residual_squared"], lo), value(row["residual_squared"], hi)) / (row["mass"]**2 * gap)


def pair_orders(proofs, k_bounds, order):
    comparisons = []
    for a, b in combinations(order, 2):
        first, second = proofs[a], proofs[b]
        diff = [ritz(second, k) - ritz(first, k) for k in k_bounds]
        lo = None if second["uniform_squared_defect"] is None else min(diff) - second["uniform_squared_defect"]
        hi = None if first["uniform_squared_defect"] is None else max(diff) + first["uniform_squared_defect"]
        slower = a if lo is not None and lo > 0 else b if hi is not None and hi < 0 else None
        comparisons.append({"profiles": [a, b], "second_minus_first_squared": [lo, hi], "slower": slower})
    return comparisons


def frequency_bounds(row, k_bounds, scale, pi, factor):
    defect = row["uniform_squared_defect"]
    lo = Q(0) if defect is None else max(Q(0), ritz(row, k_bounds[0]) - defect)
    hi = ritz(row, k_bounds[1])
    lo_square = lo * factor * scale**2 / (4 * pi[1]**2)
    hi_square = hi * factor * scale**2 / (4 * pi[0]**2)
    lower = isqrt(lo_square.numerator // lo_square.denominator)
    upper = isqrt(hi_square.numerator // hi_square.denominator)
    return [lower, upper + (upper**2 < hi_square)]
