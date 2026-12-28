"""Exact mass, curvature and centrifugal forms for clamped polynomials."""

from fractions import Fraction as Q


def product(a, b, weight, derivative):
    value = Q(0)
    for i, one in a.items():
        for j, two in b.items():
            for k, w in weight.items():
                ai, aj = i, j
                factor = one * two * w
                for _ in range(derivative):
                    factor *= ai * aj
                    ai -= 1
                    aj -= 1
                value += Q(factor, ai+aj+k+1)
    return value


def orthogonal(dimension):
    columns = []
    for degree in range(2, dimension+2):
        phi = {degree: Q(1)}
        for prior in columns:
            coef = product(phi,prior,{0:1},0) / product(prior,prior,{0:1},0)
            for i,p in prior.items():
                phi[i] = phi.get(i,0)-coef*p
        mass = product(phi,phi,{0:1},0)
        while mass<Q(1,4):
            mass *= 4
            phi = {i:2*v for i,v in phi.items()}
        columns.append(phi)
    return columns


def properties(card):
    g, m = card["geometry"], card["material"]
    radius, span, thickness = (Q(g[k]) for k in ("root_radius_m","span_m","thickness_m"))
    density, modulus = (Q(m[k]) for k in ("density_kg_m3","youngs_modulus_Pa"))
    return radius/span, modulus*thickness**2/(12*density*span**4)


def state_matrix(dimension, eta, spin, damping):
    basis = orthogonal(dimension)
    identity = {0: Q(1)}
    geometry = {0:eta+Q(1,2),1:-eta,2:-Q(1,2)}
    mass = [product(p,p,identity,0) for p in basis]
    stiff = [[product(a,b,identity,2)+spin*product(a,b,geometry,1) for b in basis] for a in basis]
    velocity = Q(16)
    output = []
    for i in range(dimension):
        output.append([Q(0)]*dimension+[velocity*(i==j) for j in range(dimension)])
    for i in range(dimension):
        output.append([-n/(mass[i]*velocity) for n in stiff[i]]+[-damping*(i==j) for j in range(dimension)])
    return output
