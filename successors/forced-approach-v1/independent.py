"""Secondary completed-square, binary-root and factored-time reconstruction."""
from fractions import Fraction as Q


def norm_upper(x):
    x = Q(x)
    if x < 0:
        raise ValueError('secondary negative norm square')
    if not x:
        return Q(0)
    scale = 2**112
    a, b = 0, scale
    while Q(b*b, scale*scale) < x:
        b *= 2
    while b-a > 1:
        c = (a+b)//2
        if Q(c*c, scale*scale) < x:
            a = c
        else:
            b = c
    fine = Q(b, scale)
    answer = Q((fine*2**80).__ceil__(), 2**80)
    if answer*answer < x or (answer-Q(1, 2**80))**2 >= x:
        raise ValueError('secondary outward minimal root')
    return answer


def gain(L, t, alpha, tau, kappa):
    L, t, alpha, tau, kappa = map(Q, [L, t, alpha, tau, kappa])
    if L <= 0 or min(t, alpha, tau) < 0 or not 0 < kappa <= 1:
        raise ValueError('secondary spectral/form domain')
    if not t or alpha*tau*kappa >= 1:
        witness = Q(0)
    elif (t+alpha*alpha)/L+alpha*tau*kappa <= 1:
        witness = Q(1)/L
    else:
        witness = (1-alpha*tau*kappa)/(t+alpha*alpha)
    D = (1-t*witness)**2+t*(alpha*witness+tau*kappa)**2
    return {'mass_stiffness_ratio_witness_s2': witness, 'form_modulus_squared_lower': D,
        'phasor_gain_squared_upper': Q(1)/D if D else None,
        'twice_initial_energy_ratio_upper': (t/L if t > L else Q(1))/D if D else None,
        'status': 'UNIFORM_PHASOR_BOUND' if D else 'NO_UNIFORM_RESOLVENT_BOUND'}


def family_witnesses(f, op):
    L, L0, eta = [Q(op[n]) for n in ['L_s_minus2', 'L0_s_minus2', 'relative_centrifugal_form_upper']]
    l, u = map(Q, f['spectral_root_interval_s_minus1'])
    al, ah = map(Q, f['alpha_interval_s_minus1'])
    tl, th = map(Q, f['tau_interval_s'])
    beta = max(L0, (1-eta)*L)
    d, c = al+tl*beta, ah/L+th
    if not 0 < l*l <= L <= u*u or Q(f['pure_bending_mass_lower_s_minus2']) != beta or Q(f['velocity_damping_lower_s_minus1']) != d or Q(f['damping_to_stiffness_upper_s']) != c:
        raise ValueError('secondary inherited energy constants')
    if not f['candidates']:
        if d != 0:
            raise ValueError('secondary missing energy witnesses')
        return 0
    if len(f['candidates']) != 3 or [x['mix'] for x in f['candidates']] != ['1/8', '1/4', '1/2']:
        raise ValueError('secondary inherited mixing cohort')
    for candidate in f['candidates']:
        e = Q(candidate['mix'])*min(l, d)
        low, high = (l-e)/l, (l+e+e*c*l)/l
        values = {'epsilon_s_minus1': e, 'lyapunov_lower': low, 'lyapunov_upper': high,
            'energy_prefactor': high/low, 'energy_rate_s_minus1': 2*e/high, 'dissipation_margin_s_minus1': d-2*e}
        if low < Q(1, 2) or d < 2*e or any(Q(candidate[n]) != value for n, value in values.items()):
            raise ValueError('secondary inherited Lyapunov inequality')
    return len(f['candidates'])


def approach(B, tolerance, candidates):
    if tolerance is None or Q(tolerance) <= 0:
        status = 'NO_STRICT_ERROR_MARGIN'
    elif B is None:
        status = 'NO_UNIFORM_RESOLVENT_BOUND'
    elif Q(B) <= Q(tolerance)**2:
        status = 'INSTANT_ENERGY_NONINCREASE_BOUND'
    elif not candidates:
        status = 'NO_UNIFORM_ENERGY_DECAY_BOUND'
    else:
        exponents, times = [], []
        for c in candidates:
            P, rate = Q(c['energy_prefactor']), Q(c['energy_rate_s_minus1'])
            ratio = P*Q(B)/Q(tolerance)**2
            m = 0
            while 2**m < ratio:
                m += 1
                if m > 4096:
                    raise ValueError('secondary exponent capacity')
            if m < 1 or not 2**(m-1) < ratio <= 2**m or P < 1 or rate <= 0:
                raise ValueError('secondary integer contraction certificate')
            exponents.append(m)
            times.append(Q(m)/rate)
        best = 0
        for j in range(1, len(times)):
            if times[j] < times[best]:
                best = j
        return {'status': 'SUFFICIENT_ALL_FUTURE_BOUND', 'candidate_index': best, 'integer_exponents': exponents}
    return {'status': status, 'candidate_index': None, 'integer_exponents': []}


def target(job, family, budget):
    budget = Q(budget)
    margin = None if job['steady_norm_upper'] is None else budget-Q(job['steady_norm_upper'])
    return {'budget': budget, 'quasistatic_margin': margin,
        'periodic': approach(job['twice_initial_energy_ratio_upper'], budget, family['candidates']),
        'quasistatic': approach(job['twice_initial_energy_ratio_upper'], margin, family['candidates'])}
