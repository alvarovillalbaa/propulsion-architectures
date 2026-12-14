"""Exact coefficients for the active and inactive common-form bounds."""

from fractions import Fraction as Q
from math import ceil, isqrt


def spectral_floor(stiffness, bits):
    scaled = stiffness*(1 << (2*bits))
    return Q(isqrt(scaled.numerator//scaled.denominator),1 << bits)


def witness(damping, upper, ell, fraction, duty):
    scale = 4*damping/(4+damping*upper)
    epsilon = fraction*min(ell,scale)
    k = epsilon/ell
    mu = 2*epsilon*(1-epsilon/scale)
    active_rate = mu/(1+k)
    inactive_growth = 2*epsilon/(1-k*k)
    net = duty*active_rate-(1-duty)*inactive_growth
    return {'fraction':fraction,'epsilon':epsilon,'mu':mu,'active_rate_s_minus1':active_rate,
            'inactive_growth_s_minus1':inactive_growth,'net_rate_s_minus1':net,
            'prefactor':(1+k)/(1-k)}


def scenarios(damping, upper, ell, protocol):
    fixed = [('mix_'+m,Q(m)) for m in protocol['fixed_mix_fractions']]
    results = []
    for entry in protocol['active_fractions']:
        duty = Q(entry)
        candidates = list(fixed)
        if duty>Q(1,2):
            candidates.append(('adaptive',(2*duty-1)/(4*duty)))
        witnesses = {name:witness(damping,upper,ell,fraction,duty) for name,fraction in candidates}
        state = 'CERTIFIED' if any(w['net_rate_s_minus1']>0 for w in witnesses.values()) else 'BOUND_INCONCLUSIVE'
        results.append({'duty':entry,'status':state,'witnesses':witnesses})
    return results


def time_bound(candidate, steps, duration):
    rate = candidate['net_rate_s_minus1']
    factor = candidate['prefactor']
    return ceil((Q(7,10)*steps+factor-1)/(rate*duration))


def select_time(scenario, power, window):
    options = [(time_bound(report,power,window),name) for name,report in scenario['witnesses'].items()
               if report['net_rate_s_minus1']>0]
    if not options:
        return {'duty':scenario['duty'],'status':'BOUND_INCONCLUSIVE'}
    count,label = min(options)
    return {'duty':scenario['duty'],'status':'CERTIFIED','candidate':label,
            'sufficient_windows':count,'sufficient_time_s':count*window}
