"""Whole-form phasor coercivity, rest energy and exact factored horizons."""
from fractions import Fraction as Q
from math import isqrt


def root_upper(x):
    x = Q(x)
    if x < 0:
        raise ValueError('nonnegative norm square')
    n = 2**80
    k = isqrt(x.numerator*n*n//x.denominator)
    low = Q(k, n)
    return low if low*low == x else Q(k+1, n)


def resolvent(L, t, alpha, tau, kappa):
    L, t, alpha, tau, kappa = map(Q, [L, t, alpha, tau, kappa])
    if L <= 0 or min(t, alpha, tau) < 0 or not 0 < kappa <= 1:
        raise ValueError('positive spectral/form domain')
    if t == 0:
        a, D = Q(0), Q(1)
    else:
        A, B, C = t*(t+alpha*alpha), t*(alpha*tau*kappa-1), 1+t*tau*tau*kappa*kappa
        a = min(Q(1)/L, max(Q(0), -B/A))
        D = A*a*a+2*B*a+C
    if D < 0:
        raise ValueError('negative modulus square')
    return {'mass_stiffness_ratio_witness_s2': a, 'form_modulus_squared_lower': D,
        'phasor_gain_squared_upper': Q(1)/D if D else None,
        'twice_initial_energy_ratio_upper': max(Q(1), t/L)/D if D else None,
        'status': 'UNIFORM_PHASOR_BOUND' if D else 'NO_UNIFORM_RESOLVENT_BOUND'}


def ceil_log2(x):
    x = Q(x)
    if x <= 1:
        return 0
    k = max(0, x.numerator.bit_length()-x.denominator.bit_length())
    k += x > 2**k
    if k > 4096:
        raise ValueError('bounded exponent capacity')
    return k


def horizon(initial, tolerance, candidates):
    tolerance = Q(tolerance) if tolerance is not None else Q(0)
    if tolerance <= 0:
        return {'status': 'NO_STRICT_ERROR_MARGIN', 'candidate_index': None, 'integer_exponents': []}
    if initial is None:
        return {'status': 'NO_UNIFORM_RESOLVENT_BOUND', 'candidate_index': None, 'integer_exponents': []}
    initial = Q(initial)
    if initial <= 0:
        raise ValueError('positive initial energy ratio')
    if initial <= tolerance*tolerance:
        return {'status': 'INSTANT_ENERGY_NONINCREASE_BOUND', 'candidate_index': None, 'integer_exponents': []}
    if not candidates:
        return {'status': 'NO_UNIFORM_ENERGY_DECAY_BOUND', 'candidate_index': None, 'integer_exponents': []}
    exponents, times = [], []
    for c in candidates:
        P, r = Q(c['energy_prefactor']), Q(c['energy_rate_s_minus1'])
        if P < 1 or r <= 0:
            raise ValueError('positive uniform energy certificate')
        m = ceil_log2(P*initial/(tolerance*tolerance))
        exponents.append(m)
        times.append(Q(m)/r)
    best = min(range(len(times)), key=lambda j: (times[j], j))
    return {'status': 'SUFFICIENT_ALL_FUTURE_BOUND', 'candidate_index': best, 'integer_exponents': exponents}


def target(job, family, budget):
    budget = Q(budget)
    if budget <= 0:
        raise ValueError('positive amplitude budget')
    margin = None if job['steady_norm_upper'] is None else budget-Q(job['steady_norm_upper'])
    initial = job['twice_initial_energy_ratio_upper']
    return {'budget': budget, 'quasistatic_margin': margin,
        'periodic': horizon(initial, budget, family['candidates']),
        'quasistatic': horizon(initial, margin, family['candidates'])}
