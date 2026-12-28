"""Sharp uniform phasor-error intervals for a continuous mass-damping card."""
from fractions import Fraction as Q


def squared_error(lam, nu2, alpha):
    lam, nu2, alpha = map(Q, (lam, nu2, alpha))
    if not lam > nu2 >= 0 or alpha < 0:
        raise ValueError('strict subcritical positive operator domain')
    return (nu2*nu2+alpha*alpha*nu2)/((lam-nu2)**2+alpha*alpha*nu2)


def enclose(interval, nu2, rates):
    lo, hi = map(Q, interval)
    nu2 = Q(nu2)
    amin, amax = map(Q, rates)
    if not 0 < lo <= hi or nu2 < 0 or not 0 <= amin <= amax:
        raise ValueError('operator/forcing/damping domain')
    if nu2 >= hi:
        return {'separation': 'NOT_BELOW_FIRST_MODE', 'worst_squared_error_interval': None,
                'best_squared_error_interval': None, 'positive_rate_effect': 'UNAVAILABLE'}
    if nu2 >= lo:
        return {'separation': 'SEPARATION_UNRESOLVED', 'worst_squared_error_interval': None,
                'best_squared_error_interval': None, 'positive_rate_effect': 'UNAVAILABLE'}
    at_hi = [squared_error(hi, nu2, a) for a in [amin, amax]]
    at_lo = [squared_error(lo, nu2, a) for a in [amin, amax]]
    if nu2 == 0:
        effect = 'STATIC_FREQUENCY_IDENTITY'
    elif lo > 2*nu2:
        effect = 'INCREASES_FOR_POSITIVE_RATE'
    elif hi < 2*nu2:
        effect = 'DECREASES_FOR_POSITIVE_RATE'
    elif lo == hi == 2*nu2:
        effect = 'INDEPENDENT_ERROR_ONE'
    else:
        effect = 'EFFECT_SIGN_UNRESOLVED'
    return {'separation': 'PROVEN_BELOW_FIRST_MODE',
        'worst_squared_error_interval': [max(at_hi), max(at_lo)],
        'best_squared_error_interval': [min(at_hi), min(at_lo)], 'positive_rate_effect': effect}


def decision(bound, budget):
    b2 = Q(budget)**2
    if bound['separation'] != 'PROVEN_BELOW_FIRST_MODE':
        return bound['separation']
    worst, best = bound['worst_squared_error_interval'], bound['best_squared_error_interval']
    if worst[1] <= b2:
        return 'ROBUST_UNIFORM_BUDGET_CERTIFIED'
    if best[0] > b2:
        return 'ALL_RATE_UNIFORM_BUDGET_REFUTED'
    if worst[0] > b2:
        return 'SOME_RATE_UNIFORM_BUDGET_REFUTED'
    return 'UNIFORM_BUDGET_UNRESOLVED'
