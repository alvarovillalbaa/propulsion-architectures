"""Continuum form bounds; material viscosity excludes centrifugal stiffness."""
from fractions import Fraction as Q
from math import isqrt


def root_interval(x, bits=80):
    x = Q(x)
    if x < 0 or type(bits) is not int or bits < 1:
        raise ValueError('nonnegative root/positive precision')
    scale = 1 << bits
    n = isqrt((x.numerator*scale*scale)//x.denominator)
    low = Q(n, scale)
    return [low, low if low*low == x else Q(n+1, scale)]


def centrifugal_trace(parts, radius):
    """Integral T(x)*integral_0^x 1/B(s)ds dx, integrating cubic pieces."""
    radius = Q(radius)
    prefix = total = Q(0)
    for i, s in enumerate(parts):
        a, b, B, mu = [Q(s[k]) for k in ['a', 'b', 'B', 'mu']]
        outboard = sum((Q(t['mu'])*(radius*(Q(t['b'])-Q(t['a']))+(Q(t['b'])**2-Q(t['a'])**2)/2) for t in parts[i+1:]), Q(0))
        tension = [outboard+mu*(radius*b+b*b/2), -mu*radius, -mu/2]
        compliance = [prefix-a/B, 1/B]
        poly = [Q(0)]*4
        for j, v in enumerate(tension):
            for k, w in enumerate(compliance):
                poly[j+k] += v*w
        total += sum((v*(b**(j+1)-a**(j+1))/(j+1) for j, v in enumerate(poly)), Q(0))
        prefix += (b-a)/B
    if total <= 0:
        raise ValueError('positive centrifugal trace')
    return total


def rayleigh(lam, t, alpha, tau):
    lam, t, alpha, tau = map(Q, (lam, t, alpha, tau))
    if not lam > t >= 0 or min(alpha, tau) < 0:
        raise ValueError('Rayleigh subcritical domain')
    rate = alpha+tau*lam
    return (t*t+t*rate*rate)/((lam-t)**2+t*rate*rate)


def floor_squared(t, tau):
    x = Q(t)*Q(tau)**2
    return x/(1+x)


def enclose(interval, t, rates, times, eta):
    lo, hi = map(Q, interval)
    t, eta = map(Q, (t, eta))
    a, b = map(Q, rates)
    c, e = map(Q, times)
    if not 0 < lo <= hi or t < 0 or not 0 <= a <= b or not 0 <= c <= e or not 0 <= eta < 1:
        raise ValueError('operator/forcing/material-rate domain')
    separation = 'NOT_BELOW_FIRST_MODE' if t >= hi else 'SEPARATION_UNRESOLVED' if t >= lo else 'PROVEN_BELOW_FIRST_MODE'
    floors = [floor_squared(t, c), floor_squared(t, e)]
    out = {'separation': separation, 'high_mode_floor_squared_interval': floors,
        'rayleigh_worst_squared_error_interval': None, 'rayleigh_best_squared_error_interval': None,
        'perturbation_norm_squared_upper': None, 'worst_squared_error_interval': None, 'best_squared_error_interval': None}
    if t >= lo:
        if c == 0:
            out['response_status'] = 'PARENT_SEPARATION_BOUNDARY_RETAINED'
            return out
        # Imaginary coercivity of material bending, without a spectral gap.
        upper = (1+root_interval(1/(t*c*c*(1-eta)**2))[1])**2
        out.update(response_status='POSITIVE_VISCOSITY_INVERTIBLE', worst_squared_error_interval=[floors[1], upper], best_squared_error_interval=[floors[0], upper])
        return out
    ends = [[rayleigh(lam, t, aa, tt) for aa, tt in [(a, c), (b, e)]] for lam in [hi, lo]]
    worst, best = [[op(v) for v in ends] for op in [max, min]]
    d = 1-t/lo
    delta2 = t*e*e*eta*eta/(d*d*(d*d+t*e*e))
    out.update(response_status='SUBCRITICAL_FORM_BOUND', rayleigh_worst_squared_error_interval=worst,
        rayleigh_best_squared_error_interval=best, perturbation_norm_squared_upper=delta2)
    if delta2 == 0:
        out.update(worst_squared_error_interval=worst, best_squared_error_interval=best)
    else:
        delta = root_interval(delta2)[1]
        def expand(v, floor):
            return [max(floor, max(Q(0), root_interval(v[0])[0]-delta)**2), (root_interval(v[1])[1]+delta)**2]
        out.update(worst_squared_error_interval=expand(worst, floors[1]), best_squared_error_interval=expand(best, floors[0]))
    return out


def decision(row, budget):
    if row['worst_squared_error_interval'] is None:
        return row['separation']
    b2 = Q(budget)**2
    if row['worst_squared_error_interval'][1] <= b2:
        return 'ROBUST_UNIFORM_BUDGET_CERTIFIED'
    if row['best_squared_error_interval'][0] > b2:
        return 'ALL_RATE_UNIFORM_BUDGET_REFUTED'
    if row['worst_squared_error_interval'][0] > b2:
        return 'SOME_RATE_UNIFORM_BUDGET_REFUTED'
    return 'UNIFORM_BUDGET_UNRESOLVED'
