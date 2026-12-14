"""Reconstruct the rational inequalities and probe periodic damping histories."""

from collections import Counter
from fractions import Fraction as Q
import math


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def step(frequency, rate, time):
    """Constant-rate propagator in the energy coordinates (omega q, q')."""
    half = rate/2
    discriminant = half**2 - frequency**2
    if discriminant > 0:
        root = math.sqrt(discriminant)
        cosine, sine = math.cosh(root*time), math.sinh(root*time)/root
    elif discriminant < 0:
        root = math.sqrt(-discriminant)
        cosine, sine = math.cos(root*time), math.sin(root*time)/root
    else:
        cosine, sine = 1, time
    weight = math.exp(-half*time)
    return (weight*(cosine+half*sine), weight*frequency*sine,
            -weight*frequency*sine, weight*(cosine-half*sine))


def multiply(left, right):
    a, b, c, d = left
    p, q, r, s = right
    return a*p+b*r, a*q+b*s, c*p+d*r, c*q+d*s


def probe(peak, window, share, frequency, settings, loss):
    on = window*share
    off = window-on
    patterns = {'front': [(peak,on),(0,off)], 'back': [(0,off),(peak,on)],
                'split': [(peak,on/2),(0,off/2),(peak,on/2),(0,off/2)]}
    count, tightest = 0, math.inf
    tolerance = float(settings['rounding_allowance'])
    for multiplier in settings['frequency_multipliers']:
        for name in settings['periodic_window_patterns']:
            propagator = (1, 0, 0, 1)
            for rate, time in patterns[name]:
                propagator = multiply(step(frequency*multiplier, rate, time), propagator)
            a, b, c, d = propagator
            require(abs(a*d-b*c - math.exp(-peak*on)) <= tolerance, 'periodic determinant')
            # Largest eigenvalue of P^T P using its diagonal difference and Gram cross term.
            first, last, cross = a*a+c*c, b*b+d*d, a*b+c*d
            retained = (first+last+math.hypot(first-last, 2*cross))/2
            margin = (1-loss) - retained
            require(margin >= -tolerance, 'periodic energy ratio exceeds certified upper')
            count += 1
            tightest = min(tightest, margin)
    return count, tightest


def audit(protocol, parent, result):
    duration = Q(protocol['window_s'])
    scale = 2**protocol['exact_arithmetic']['frequency_lower_dyadic_bits']
    joins, cases, periodic_count = 0, 0, 0
    minimum_margin = math.inf
    classes = Counter()
    powers_by_view = {row['view_role_id']: [] for row in parent['views']}
    by_view = {row['view_role_id']: row for row in result['views']}
    exposures = protocol['integrated_floor_fractions_of_peak_times_window']
    for index, (old, new) in enumerate(zip(parent['families'], result['families'], strict=True)):
        require(index == old['family_id'] == new['family_id'] and old['operator_id'] == new['operator_id'] and
                old['status'] == new['parent_status'], 'family identity')
        rate = Q(old['alpha_interval_s_minus1'][1])
        tau = Q(old['tau_interval_s'][1])
        require(rate == Q(new['upper_rate_s_minus1']), 'fixed parent peak')
        expected_status = 'nonzero_material_viscosity' if tau else 'mass_only_positive' if rate else 'mass_only_no_damping'
        require(new['status'] == expected_status, 'mass-only scenario membership')
        frequency = Q(new['frequency_lower_s_minus1'])
        stiffness = Q(parent['operators'][new['operator_id']]['L_s_minus2'])
        require(frequency > 0 and (frequency*scale).denominator == 1 and
                frequency**2 <= stiffness < (frequency+Q(1, scale))**2, 'outward frequency roundoff')
        expected_shares = exposures if tau == 0 and rate > 0 else []
        require([row['dose_fraction'] for row in new['scenarios']] == expected_shares, 'exposure cohort')
        for row in new['scenarios']:
            share, dose, loss = (Q(row[key]) for key in ('dose_fraction', 'dose_lower', 'loss_fraction_lower'))
            require(dose == share*rate*duration and 0 < dose <= rate*duration, 'correct integrated floor')
            # Use the integer-scaled identity with no rounded transcendental evaluations.
            lhs = 3*loss*rate**2*(7*frequency*duration+22)**2*(7+5*dose)**2
            rhs = 2*dose**3*7**4*frequency**2
            require(lhs == rhs and 0 < loss <= Q(7, 30), 'contraction identity')
            count, margin = probe(float(rate),float(duration),float(share),float(frequency),
                                  protocol['diagnostics'],float(loss))
            periodic_count += count
            minimum_margin = min(minimum_margin, margin)
            cases += 1
    for old, new in zip(parent['views'], result['views'], strict=True):
        inherited = dict(new)
        state = inherited.pop('intermittent_status')
        require(inherited == old and state == result['families'][old['family_id']]['status'], 'preserved view')
    for old, new in zip(parent['target_roles'], result['target_roles'], strict=True):
        keys = ('view_role_id', 'family_id', 'target_power', 'energy_fraction')
        require(all(old[k] == new[k] for k in keys) and old['status'] == new['parent_status'] and
                old['horizon_s'] == new['parent_horizon_s'], 'preserved target')
        require(Q(new['energy_fraction']) == Q(1, 2**new['target_power']), 'energy fraction')
        family = result['families'][new['family_id']]
        view = by_view[new['view_role_id']]
        require(view['family_id'] == new['family_id'] and new['intermittent_status'] == family['status'],
                'target family and view join')
        classes[new['intermittent_status']] += 1
        powers_by_view[new['view_role_id']].append(new['target_power'])
        for row, scenario in zip(new['scenarios'], family['scenarios'], strict=True):
            windows = row['sufficient_windows']
            loss = Q(scenario['loss_fraction_lower'])
            require(row['dose_fraction'] == scenario['dose_fraction'] and windows > 0 and
                    (windows-1)*10*loss < 7*new['target_power'] <= windows*10*loss and
                    Q(row['sufficient_time_s']) == windows*duration, 'correct sufficient-window rounding')
            joins += 1
    require(classes == {'mass_only_positive': 234, 'mass_only_no_damping': 78,
                        'nonzero_material_viscosity': 624}, 'all inherited target roles')
    require(all(powers == protocol['target_powers'] for powers in powers_by_view.values()), 'target powers by view')
    return {'status': 'PASS', 'freeze_sha256': result['freeze_sha256'], 'paired_scenario_checks': cases,
            'scenario_target_checks': joins, 'target_classes': dict(classes),
            'periodic_analytic_propagator_checks': periodic_count,
            'smallest_sampled_retained_energy_margin': format(minimum_margin, '.10g'),
            'periodic_checks_are_diagnostics': True}
