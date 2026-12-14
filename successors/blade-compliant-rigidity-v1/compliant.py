"""Evaluate consistent rigidity, root and speed scalings for a trial family."""

from fractions import Fraction as Q
from math import prod


def polynomial_at(basis, where):
    return sum(value * prod((where - other) / (k - other) for other, _ in basis if other != k)
               for k, value in basis)


def trial_family(cells, saved, nominal, exact_forms, multiply):
    theta = Q(saved["theta"])
    g = list(map(Q, saved["g"]))
    forms = [{name: Q(saved[name]) for name in ("elastic", "mass", "geometric")}
             | {"numerator": list(map(Q, saved["numerator"]))}]
    nodes = tuple(nominal * f for f in (1, Q(1, 2), 2, 4))
    forms.extend(exact_forms(cells, theta, g, alpha, multiply) for alpha in nodes[1:])
    first = forms[0]
    elastic = first["elastic"] - nominal * theta**2
    for x, row in zip(nodes, forms, strict=True):
        if (row["elastic"] != elastic + x * theta**2 or row["mass"] != first["mass"]
                or row["geometric"] != first["geometric"]):
            raise ValueError("spring normalization must preserve mass and geometric stiffness")
    polynomials = [[(x, x * v["numerator"][j]) for x, v in zip(nodes, forms, strict=True)][:4 - j]
                   for j in range(3)]
    return theta, g, elastic, first["mass"], first["geometric"], polynomials


def at_spring(family, effective):
    theta, g, elastic, mass, geometric, polynomials = family
    return {"theta": theta, "g": g, "elastic": elastic + effective * theta**2,
            "mass": mass, "geometric": geometric,
            "numerator": [polynomial_at(poly, effective) / effective for poly in polynomials]}


def endpoints(row, beta, a, k, ritz, defect):
    scaled_speed = k / a
    upper = a * ritz(row, scaled_speed)
    loss = defect(row, beta, scaled_speed)
    return None if loss is None else upper - a * loss, upper


def order_margin(rows, betas, scales, speed, ritz, defect, reverse=False):
    lower = []
    low_profile, high_profile = (1, 0) if reverse else (0, 1)
    for k in speed:
        _, a = endpoints(rows[low_profile], betas[low_profile], scales[low_profile], k, ritz, defect)
        b, _ = endpoints(rows[high_profile], betas[high_profile], scales[high_profile], k, ritz, defect)
        if b is None:
            return None
        lower.append(b - a)
    return min(lower)


def find_bracket(probe, ceiling):
    """Keep proved endpoints on both sides of uncertain trial results."""
    if probe(0) != "ordered":
        raise ValueError("inherited nominal order must certify")
    top = probe(ceiling)
    if top == "ordered":
        return ceiling, None
    lower, unknown = 0, ceiling
    high = ceiling if top == "reversed" else None
    while unknown - lower > 1:
        mid = (lower + unknown) // 2
        verdict = probe(mid)
        if verdict == "ordered":
            lower = mid
        else:
            unknown = mid
            if verdict == "reversed":
                high = mid
    if high is None:
        return lower, None
    lower_search = lower
    while high - lower_search > 1:
        mid = (high + lower_search) // 2
        if probe(mid) == "reversed":
            high = mid
        else:
            lower_search = mid
    return lower, high
