"""Exact whole-form Lyapunov bounds; no spatial truncation or simulation."""
from fractions import Fraction as Q
from math import isqrt


def interval(raw):
    a, b = map(Q, raw)
    if not 0 <= a <= b:
        raise ValueError('nonnegative closed parameter interval')
    return a, b


def root(x, bits=80):
    x = Q(x)
    if x <= 0 or type(bits) is not int or not 1 <= bits <= 256:
        raise ValueError('positive root/bit range')
    n = 1 << bits
    k = isqrt(x.numerator*n*n//x.denominator)
    lo = Q(k, n)
    return [lo, lo if lo*lo == x else Q(k+1, n)]


def ceil_log2(x):
    x = Q(x)
    if x < 1:
        raise ValueError('prefactor must be at least one')
    k = max(0, x.numerator.bit_length()-x.denominator.bit_length())
    return k if x <= 2**k else k+1


def family(L, L0, eta, alpha, tau, mixes, targets):
    L, L0, eta = map(Q, [L, L0, eta])
    alo, ahi = interval(alpha)
    tlo, thi = interval(tau)
    mixes = list(map(Q, mixes))
    if not 0 < L0 <= L or not 0 <= eta < 1 or not mixes or any(not 0 < v <= Q(1, 2) for v in mixes):
        raise ValueError('coercivity/form/mixing domain')
    if len(set(mixes)) != len(mixes) or not targets or any(type(n) is not int or not 1 <= n <= 64 for n in targets):
        raise ValueError('distinct mixes/positive target powers')
    l, u = root(L)
    if l <= 0:
        raise ValueError('positive root unresolved at registered precision')
    pure = max(L0, (1-eta)*L)
    d = alo+tlo*pure
    c = ahi/L+thi
    base = {'spectral_root_interval_s_minus1': [l, u], 'pure_bending_mass_lower_s_minus2': pure,
        'velocity_damping_lower_s_minus1': d, 'damping_to_stiffness_upper_s': c}
    if d == 0:
        return {**base, 'status': 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION', 'candidates': [],
            'targets': [{'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': None,
                'horizon_s': None, 'status': 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION'} for n in targets]}
    candidates = []
    for theta in mixes:
        epsilon = theta*min(d, l)
        low = 1-epsilon/l
        high = 1+epsilon/l+epsilon*c
        prefactor, rate = high/low, 2*epsilon/high
        exponent = ceil_log2(prefactor)
        candidates.append({'mix': theta, 'epsilon_s_minus1': epsilon, 'lyapunov_lower': low, 'lyapunov_upper': high,
            'energy_prefactor': prefactor, 'energy_rate_s_minus1': rate, 'dissipation_margin_s_minus1': d-2*epsilon,
            'prefactor_binary_ceiling_power': exponent,
            'targets': [{'target_power': n, 'integer_exponent': exponent+n, 'horizon_s': (exponent+n)/rate} for n in targets]})
    selected = []
    for i, n in enumerate(targets):
        best = min(range(len(candidates)), key=lambda j: (candidates[j]['targets'][i]['horizon_s'], j))
        selected.append({'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': best,
            'horizon_s': candidates[best]['targets'][i]['horizon_s'], 'status': 'UNIFORM_ALL_FUTURE_ENERGY_CONTRACTION'})
    return {**base, 'status': 'UNIFORM_EXPONENTIAL_ENERGY_DECAY', 'candidates': candidates, 'targets': selected}
