"""Common Lyapunov form for arbitrary measurable damping in a closed rectangle."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt


def interval(raw):
    a, b = map(Q, raw)
    if not 0 <= a <= b:
        raise ValueError('nonnegative damping interval')
    return a, b


@lru_cache(maxsize=4096)
def root(value):
    value = Q(value)
    if value < 0:
        raise ValueError('nonnegative scalar discriminant')
    scale = 2**80
    n = isqrt(value.numerator*scale*scale//value.denominator)
    low = Q(n, scale)
    return [low, low if low*low == value else Q(n+1, scale)]


def ceil_log2(x):
    if x < 1:
        raise ValueError('energy prefactor at least one')
    n = max(0, x.numerator.bit_length()-x.denominator.bit_length())
    return n if x <= 2**n else n+1


def family(L, L0, eta, alpha, tau, mixes, targets):
    L, L0, eta = map(Q, [L, L0, eta])
    alo, ahi = interval(alpha)
    tlo, thi = interval(tau)
    mixes = list(map(Q, mixes))
    if not 0 < L0 <= L or not 0 <= eta < 1 or not mixes or len(set(mixes)) != len(mixes) or any(not 0 < t <= Q(1, 2) for t in mixes):
        raise ValueError('coercivity and mixing domain')
    if not targets or any(type(n) is not int or not 1 <= n <= 64 for n in targets):
        raise ValueError('positive energy target powers')
    roots = root(L)
    l = roots[0]
    if not l:
        raise ValueError('source coercivity root unresolved')
    beta = max(L0, (1-eta)*L)
    d = alo+tlo*beta
    cref, cmax = alo/L+tlo, ahi/L+thi
    h = (ahi-alo)/L+thi-tlo
    zeta = max((ahi-alo)/ahi if ahi else Q(0), (thi-tlo)/thi if thi else Q(0))
    q = zeta*h
    base = {'spectral_root_interval_s_minus1': roots, 'pure_bending_mass_lower_s_minus2': beta,
        'velocity_damping_lower_s_minus1': d, 'reference_damping_to_stiffness_upper_s': cref,
        'maximum_damping_to_stiffness_upper_s': cmax, 'damping_spread_to_stiffness_upper_s': h,
        'relative_spread_to_actual_damping_upper': zeta, 'cross_form_product_upper_s': q}
    if d == 0:
        return {**base, 'status': 'UNDAMPED_HISTORY_NO_UNIFORM_CONTRACTION', 'candidates': [],
            'targets': [{'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': None, 'horizon_s': None,
                'status': 'UNDAMPED_HISTORY_NO_UNIFORM_CONTRACTION'} for n in targets]}
    candidates = []
    for theta in mixes:
        epsilon = theta*min(l, 4*d/(4+d*q))
        low, high = 1-epsilon/l, 1+epsilon/l+epsilon*cref
        R = (d-2*epsilon)**2+epsilon*epsilon*d*q
        numerator = 4*d*epsilon-(4+d*q)*epsilon*epsilon
        radical = [abs(d-2*epsilon)]*2 if q == 0 else root(R)
        mu = [2*epsilon]*2 if q == 0 else [numerator/(d+radical[1]), numerator/(d+radical[0])]
        determinant = (d-epsilon-mu[0]/2)*(epsilon-mu[0]/2)-epsilon*epsilon*d*q/4
        if not 0 < low <= high or numerator <= 0 or mu[0] <= 0 or determinant < 0:
            raise ValueError('positive common Lyapunov certificate')
        prefactor, rate = high/low, mu[0]/high
        exponent = ceil_log2(prefactor)
        candidates.append({'mix': theta, 'epsilon_s_minus1': epsilon, 'lyapunov_lower': low, 'lyapunov_upper': high,
            'energy_prefactor': prefactor, 'energy_rate_s_minus1': rate, 'discriminant_s_minus2': R,
            'discriminant_root_interval_s_minus1': radical, 'dissipation_numerator_s_minus2': numerator,
            'dissipation_coefficient_interval_s_minus1': mu, 'dissipation_matrix_determinant_lower_s_minus2': determinant,
            'prefactor_binary_ceiling_power': exponent,
            'targets': [{'target_power': n, 'integer_exponent': exponent+n, 'horizon_s': (exponent+n)/rate} for n in targets]})
    chosen = []
    for i, n in enumerate(targets):
        best = min(range(len(candidates)), key=lambda j: (candidates[j]['targets'][i]['horizon_s'], j))
        chosen.append({'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': best,
            'horizon_s': candidates[best]['targets'][i]['horizon_s'], 'status': 'UNIFORM_ALL_FUTURE_HISTORY_ENERGY_CONTRACTION'})
    return {**base, 'status': 'UNIFORM_ARBITRARY_DAMPING_HISTORY_ENERGY_DECAY', 'candidates': candidates, 'targets': chosen}
