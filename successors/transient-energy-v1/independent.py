"""Separate Simpson geometry and binary-search/algebra certificate reader."""
from fractions import Fraction as Q


def root112(x):
    x = Q(x)
    if x <= 0:
        raise ValueError('positive secondary root')
    scale = 2**112
    a, b = 0, scale
    while Q(b*b, scale*scale) < x:
        b *= 2
    while b-a > 1:
        middle = (a+b)//2
        if Q(middle*middle, scale*scale) <= x:
            a = middle
        else:
            b = middle
    if Q(b*b, scale*scale) == x:
        a = b
    lo = Q(a, scale)
    return lo, lo if lo*lo == x else Q(a+1, scale)


def centrifugal_fubini(card):
    parts = [{k: Q(s[k]) for k in ['a', 'b', 'B', 'mu']} for s in card['sections']]
    if not parts or Q(card['root_radius_m']) < 0:
        raise ValueError('secondary positive geometry')
    end = Q(0)
    result = Q(0)
    for s in parts:
        if s['a'] != end or s['b'] <= s['a'] or min(s['B'], s['mu']) <= 0:
            raise ValueError('secondary contiguous geometry')
        end = s['b']
        def outer(y):
            inner = sum((y*(min(y, p['b'])-p['a'])-(min(y, p['b'])**2-p['a']**2)/2)/p['B']
                for p in parts if p['a'] < y)
            return s['mu']*(Q(card['root_radius_m'])+y)*inner
        a, b = s['a'], s['b']
        result += (b-a)*(outer(a)+4*outer((a+b)/2)+outer(b))/6
    return result


def rebuild(L, L0, eta, alpha, tau, mixes, targets):
    L, L0, eta = Q(L), Q(L0), Q(eta)
    al, ah = map(Q, alpha)
    tl, th = map(Q, tau)
    if not 0 < L0 <= L or not 0 <= eta < 1 or not 0 <= al <= ah or not 0 <= tl <= th:
        raise ValueError('secondary form domain')
    fine_lo, fine_hi = root112(L)
    n = 2**80
    l = Q((fine_lo*n).__floor__(), n)
    if l <= 0:
        raise ValueError('secondary positive root unresolved')
    u = l if l*l == L else l+Q(1, n)
    if not l <= fine_lo <= fine_hi <= u:
        raise ValueError('80-bit root does not contain secondary 112-bit root')
    beta = L0 if L0 >= L-eta*L else L-eta*L
    damping = al+tl*beta
    c = (ah+th*L)/L
    out = {'spectral_root_interval_s_minus1': [l, u], 'pure_bending_mass_lower_s_minus2': beta,
        'velocity_damping_lower_s_minus1': damping, 'damping_to_stiffness_upper_s': c}
    if damping == 0:
        if al != 0 or tl != 0:
            raise ValueError('missing undamped member')
        return {**out, 'status': 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION', 'candidates': [],
            'targets': [{'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': None,
                'horizon_s': None, 'status': 'UNDAMPED_MEMBER_NO_UNIFORM_CONTRACTION'} for n in targets]}
    cs = []
    for mix in mixes:
        mix = Q(mix)
        if not 0 < mix <= Q(1, 2):
            raise ValueError('secondary positive Lyapunov mix')
        e = mix*(l if l < damping else damping)
        low = (l-e)/l
        high = (l+e+e*c*l)/l
        P = high/low
        rate = 2*e*l/(l+e+e*c*l)
        margin = damping-2*e
        if not Q(1, 2) <= low < 1 or margin < 0 or P <= 1 or rate <= 0:
            raise ValueError('secondary Lyapunov positivity/dissipation')
        power = 0
        while 2**power < P:
            power += 1
        hs = []
        for n in targets:
            exponent = power+n
            T = Q(exponent, 1)/rate
            if rate*T != exponent or P*Q(1, 2**exponent) > Q(1, 2**n):
                raise ValueError('secondary all-future contraction horizon')
            hs.append({'target_power': n, 'integer_exponent': exponent, 'horizon_s': T})
        cs.append({'mix': mix, 'epsilon_s_minus1': e, 'lyapunov_lower': low, 'lyapunov_upper': high,
            'energy_prefactor': P, 'energy_rate_s_minus1': rate, 'dissipation_margin_s_minus1': margin,
            'prefactor_binary_ceiling_power': power, 'targets': hs})
    selected = []
    for i, n in enumerate(targets):
        best = 0
        for j in range(1, len(cs)):
            if cs[j]['targets'][i]['horizon_s'] < cs[best]['targets'][i]['horizon_s']:
                best = j
        selected.append({'target_power': n, 'energy_fraction': Q(1, 2**n), 'candidate_index': best,
            'horizon_s': cs[best]['targets'][i]['horizon_s'], 'status': 'UNIFORM_ALL_FUTURE_ENERGY_CONTRACTION'})
    return {**out, 'status': 'UNIFORM_EXPONENTIAL_ENERGY_DECAY', 'candidates': cs, 'targets': selected}
