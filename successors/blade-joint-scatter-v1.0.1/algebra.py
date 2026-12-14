"""Integrate the joint-scatter residual once as a polynomial in spring stiffness."""

from fractions import Fraction as Q
from typing import NamedTuple


class Family(NamedTuple):
    theta: Q
    g: tuple[Q, ...]
    bending: Q
    mass: Q
    geometric: Q
    spring_times_residual: tuple[tuple[Q, ...], ...]


def build(cells, theta, g, beam, multiply):
    slope = beam.primitive(g)
    slope[0] = theta
    displacement = beam.primitive(slope)
    shear = moment = axial = Q(0)
    bending, mass, geometric = Q(0), Q(0), Q(0)
    slabs = []
    squared_curvature = multiply(g, g)
    for left, right, density, tension in reversed(cells):
        shear_field = beam.antiderivative_above(beam.scaled(displacement, density), right, shear)
        m = beam.antiderivative_above(shear_field, right, moment)
        h = beam.antiderivative_above(multiply(tension, slope), right, axial)
        shear, moment, axial = (beam.value(poly, left) for poly in (shear_field, m, h))
        weights = [(right**j - left**j) / j for j in range(1, 2 * len(g) + 8)]

        def integrate(polynomial):
            return beam.dot(polynomial, weights[:len(polynomial)])

        bending += integrate(squared_curvature)
        mass += integrate(multiply(g, m))
        geometric += integrate(multiply(g, h))
        slabs.append((m, h, weights))
    mass += theta * moment
    geometric += theta * axial
    root0 = bending * moment
    root1 = theta**2 * moment - mass * theta
    root2 = geometric * moment - mass * axial
    q0 = [root0**2, 2 * root0 * root1, root1**2, Q(0)]
    q1 = [2 * root0 * root2, 2 * root1 * root2, Q(0)]
    q2 = [root2**2, Q(0)]
    for m, h, weights in slabs:
        x = beam.add(beam.scaled(m, bending), beam.scaled(g, -mass))
        y = beam.scaled(m, theta**2)
        z = beam.add(beam.scaled(m, geometric), beam.scaled(h, -mass))

        def inner(left, right):
            poly = multiply(left, right)
            return beam.dot(poly, weights[:len(poly)])

        q0[1] += inner(x, x)
        q0[2] += 2 * inner(x, y)
        q0[3] += inner(y, y)
        q1[1] += 2 * inner(x, z)
        q1[2] += 2 * inner(y, z)
        q2[1] += inner(z, z)
    if not (bending >= 0 and mass > 0 and geometric >= 0):
        raise ValueError("positive modal trial forms")
    return Family(theta, tuple(g), bending, mass, geometric, tuple(tuple(q) for q in (q0, q1, q2)))


def at_spring(family, spring, value):
    if spring <= 0:
        raise ValueError("positive effective spring")
    return {"theta": family.theta, "g": list(family.g),
            "elastic": family.bending + spring * family.theta**2, "mass": family.mass, "geometric": family.geometric,
            "numerator": [value(poly, spring) / spring for poly in family.spring_times_residual]}
