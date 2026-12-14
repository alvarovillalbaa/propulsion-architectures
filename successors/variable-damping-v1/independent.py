"""Separate binary roots, expanded dissipation polynomial and horizon search."""
from fractions import Fraction as Q
from functools import lru_cache


@lru_cache(maxsize=4096)
def root(value):
    value = Q(value)
    if value < 0:
        raise ValueError('secondary nonnegative radical')
    if not value:
        return [Q(0), Q(0)]
    scale = 2**112
    low, high = 0, scale
    while Q(high*high, scale*scale) < value:
        high *= 2
    while high-low > 1:
        middle = (low+high)//2
        if Q(middle*middle, scale*scale) <= value:
            low = middle
        else:
            high = middle
    if Q(high*high, scale*scale) == value:
        low = high
    a = Q((Q(low, scale)*2**80).__floor__(), 2**80)
    b = a if a*a == value else a+Q(1, 2**80)
    if not a*a <= value <= b*b:
        raise ValueError('secondary radical containment')
    return [a, b]


def family(L, L0, eta, alpha, tau, mixes, targets):
    L, L0, eta = Q(L), Q(L0), Q(eta)
    alo, ahi, tlo, thi = [Q(v) for pair in [alpha, tau] for v in pair]
    mixes = list(map(Q, mixes))
    if not 0 < L0 <= L or not 0 <= eta < 1 or not 0 <= alo <= ahi or not 0 <= tlo <= thi:
        raise ValueError('secondary source/form domain')
    if not mixes or len(set(mixes)) != len(mixes) or any(not 0 < x <= Q(1, 2) for x in mixes):
        raise ValueError('secondary mixing domain')
    if not targets or any(type(n) is not int or not 1 <= n <= 64 for n in targets):
        raise ValueError('secondary energy targets')
    roots = root(L)
    l = roots[0]
    if not l:
        raise ValueError('secondary positive spectral root')
    beta = L0 if L0 >= (1-eta)*L else (1-eta)*L
    d, cref, cmax = alo+tlo*beta, alo/L+tlo, ahi/L+thi
    h = (ahi-alo)/L+thi-tlo
    relative = [Q(0) if maximum == 0 else 1-minimum/maximum for minimum, maximum in [(alo, ahi), (tlo, thi)]]
    zeta = max(relative)
    q = h*zeta
    base = {'spectral_root_interval_s_minus1': roots, 'pure_bending_mass_lower_s_minus2': beta,
        'velocity_damping_lower_s_minus1': d, 'reference_damping_to_stiffness_upper_s': cref,
        'maximum_damping_to_stiffness_upper_s': cmax, 'damping_spread_to_stiffness_upper_s': h,
        'relative_spread_to_actual_damping_upper': zeta, 'cross_form_product_upper_s': q}
    if not d:
        return {**base, 'status': 'UNDAMPED_HISTORY_NO_UNIFORM_CONTRACTION', 'candidates': [],
            'targets': [{'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': None, 'horizon_s': None,
                'status': 'UNDAMPED_HISTORY_NO_UNIFORM_CONTRACTION'} for n in targets]}
    candidates = []
    for theta in mixes:
        cap = d/(1+d*q/4)
        e = theta*(l if l < cap else cap)
        a, U = 1-e/l, 1+e/l+e*cref
        R = d*d-4*d*e+(4+d*q)*e*e
        N = d*d-R
        radical = [d-2*e, d-2*e] if q == 0 else root(R)
        mu = [2*e, 2*e] if not q else [N/(d+radical[1]), N/(d+radical[0])]
        determinant = ((d-mu[0])**2-R)/4
        if not a > 0 or N <= 0 or mu[0] <= 0 or determinant < 0:
            raise ValueError('secondary common dissipation positivity')
        P, rate = U/a, mu[0]/U
        k = 0
        while 2**k < P:
            k += 1
        candidates.append({'mix': theta, 'epsilon_s_minus1': e, 'lyapunov_lower': a, 'lyapunov_upper': U,
            'energy_prefactor': P, 'energy_rate_s_minus1': rate, 'discriminant_s_minus2': R,
            'discriminant_root_interval_s_minus1': radical, 'dissipation_numerator_s_minus2': N,
            'dissipation_coefficient_interval_s_minus1': mu, 'dissipation_matrix_determinant_lower_s_minus2': determinant,
            'prefactor_binary_ceiling_power': k,
            'targets': [{'target_power': n, 'integer_exponent': n+k, 'horizon_s': Q(n+k)/rate} for n in targets]})
    selected = []
    for j, power in enumerate(targets):
        winner = 0
        for i in range(1, len(candidates)):
            if candidates[i]['targets'][j]['horizon_s'] < candidates[winner]['targets'][j]['horizon_s']:
                winner = i
        selected.append({'target_power': power, 'energy_fraction': Q(1, 2**power), 'candidate_index': winner,
            'horizon_s': candidates[winner]['targets'][j]['horizon_s'], 'status': 'UNIFORM_ALL_FUTURE_HISTORY_ENERGY_CONTRACTION'})
    return {**base, 'status': 'UNIFORM_ARBITRARY_DAMPING_HISTORY_ENERGY_DECAY', 'candidates': candidates, 'targets': selected}
