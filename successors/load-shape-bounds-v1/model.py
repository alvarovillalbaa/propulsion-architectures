"""Sharp fixed-mass/first-moment bounds for a convex beam influence function."""
from fractions import Fraction as Q


def moments(loads):
    force = moment = Q(0)
    for s in loads:
        a, b, p, q = (s[k] for k in ('a', 'b', 'q0', 'q1'))
        h = b - a
        force += h * (p + q) / 2
        moment += a * h * (p + q) / 2 + h*h * (p + 2*q) / 6
    return force, moment


def kernels(sections):
    L = sections[-1]['b']
    value = slope = Q(0)
    out, previous = [], Q(0)
    for s in sections:
        a, b, EI = (s[k] for k in ('a', 'b', 'EI'))
        if a != previous or b <= a or EI <= 0:
            raise ValueError('contiguous positive stiffness required')
        p = [value, slope, (L-a)/(2*EI), -1/(6*EI)]
        h = b-a
        value = sum(c*h**j for j, c in enumerate(p))
        slope = p[1] + 2*p[2]*h + 3*p[3]*h*h
        out.append({'a': a, 'b': b, 'coefficients': p})
        previous = b
    return out


def value(kernel, x):
    if not 0 <= x <= kernel[-1]['b']:
        raise ValueError('influence coordinate outside span')
    cell = next(c for c in kernel if c['a'] <= x <= c['b'])
    return sum(c * (x-cell['a'])**j for j, c in enumerate(cell['coefficients']))


def functional(kernel, loads):
    result = Q(0)
    for cell in kernel:
        for load in loads:
            low, high = max(cell['a'], load['a']), min(cell['b'], load['b'])
            if high <= low:
                continue
            gradient = (load['q1']-load['q0'])/(load['b']-load['a'])
            intercept = load['q0'] + gradient*(cell['a']-load['a'])
            u, v = low-cell['a'], high-cell['a']
            for j, c in enumerate(cell['coefficients']):
                result += c*intercept*(v**(j+1)-u**(j+1))/(j+1)
                result += c*gradient*(v**(j+2)-u**(j+2))/(j+2)
    return result


def bands(intervals, q):
    return [{'a': a, 'b': b, 'q0': q, 'q1': q} for a, b in intervals if b > a]


def bounds(sections, force, moment, cap_ratio):
    if force < 0 or moment < 0:
        raise ValueError('nonnegative force and moment required')
    kernel, L = kernels(sections), sections[-1]['b']
    if force == 0:
        if moment != 0:
            return {'status': 'INFEASIBLE_ZERO_FORCE_NONZERO_MOMENT'}
        return {'status': 'UNIQUE_ZERO_LOAD', 'lower_m': Q(0), 'upper_m': Q(0), 'lower_load': [], 'upper_load': []}
    mu = moment / force
    if not 0 < mu < L:
        return {'status': 'INFEASIBLE_ORDINARY_DENSITY_CENTROID'}
    if cap_ratio is None:
        return {'status': 'SHARP_UNATTAINED_DENSITY_LIMITS', 'centroid_m': mu,
            'lower_m': force*value(kernel, mu), 'upper_m': force*mu/L*value(kernel, L),
            'relaxed_lower_atoms': [[mu, force]],
            'relaxed_upper_atoms': [[Q(0), force*(1-mu/L)], [L, force*mu/L]]}
    if cap_ratio <= 0:
        raise ValueError('positive cap ratio required')
    cap = cap_ratio * force / L
    ell = force / cap
    if ell > L or mu < ell/2 or mu > L-ell/2:
        return {'status': 'INFEASIBLE_CAP_MOMENTS', 'centroid_m': mu, 'cap_N_m': cap,
            'occupied_length_m': ell, 'allowed_centroid_m': [ell/2, L-ell/2]}
    if ell == L:
        lower = upper = bands([(Q(0), L)], cap)
    else:
        left = ell*(L-ell/2-mu)/(L-ell)
        right = L-ell+left
        lower = bands([(mu-ell/2, mu+ell/2)], cap)
        upper = bands([(Q(0), left), (right, L)], cap)
    if moments(lower) != (force, moment) or moments(upper) != (force, moment):
        raise ValueError('extremal moment closure differs')
    low, high = functional(kernel, lower), functional(kernel, upper)
    if low > high:
        raise ValueError('sharp bounds reversed')
    return {'status': 'ATTAINED_UNIQUE_LOAD' if low == high else 'ATTAINED_DISTINCT_EXTREMA',
        'centroid_m': mu, 'cap_N_m': cap, 'occupied_length_m': ell,
        'lower_m': low, 'upper_m': high, 'lower_load': lower, 'upper_load': upper}


def stringify(obj):
    if isinstance(obj, Q):
        return str(obj)
    if isinstance(obj, dict):
        return {k: stringify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [stringify(v) for v in obj]
    return obj
