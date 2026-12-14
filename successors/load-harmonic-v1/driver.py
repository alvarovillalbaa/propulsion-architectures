"""Shared cohort,serialization and written enclosure recipe;separate kernels."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import time
import record


def root(value, bits=64):
    value = F(value)
    assert value >= 0
    scale = 1 << bits
    n = isqrt(value.numerator * scale * scale // value.denominator)
    exact = n * n * value.denominator == value.numerator * scale * scale
    return F(n, scale), F(n if exact else n + 1, scale)


def matrix_digest(form):
    return record.digest([v for key in ['B', 'G', 'M'] for row in form[key] for v in row] + form['rhs'])


def state_card(state):
    return {'coefficients_sha256': record.digest(state['x']), 'energy_and_residual_sha256': record.digest([state['norm2'], state['residual2']]),
        'energy_norm_interval': root(state['norm2']), 'residual_dual_bound_interval': root(state['residual2'])}


def relative(static, dynamic, nu2, lower):
    if nu2 == 0:
        return F(0), F(0)
    c = 1 - nu2 / lower
    assert c > 0
    delta = [a - b for a, b in zip(dynamic['x'], static['x'])]
    dsq = sum(delta[i] * static['A'][i][j] * delta[j] for i in range(len(delta)) for j in range(len(delta)))
    dl, du = root(dsq)
    r0 = root(static['residual2'])[1]
    rn = root(dynamic['residual2'])[1] / c
    sl = root(static['norm2'])[0]
    su = root(static['norm2'] + static['residual2'])[1]
    assert sl > 0
    lo, hi = max(F(0), dl - r0 - rn) / su, (du + r0 + rn) / sl
    hi = min(hi, nu2 / (lower - nu2))
    assert 0 <= lo <= hi
    return lo, hi


def classify(lo, hi, budget):
    return 'SOURCE_PATTERN_BUDGET_CERTIFIED' if hi <= budget else 'SOURCE_PATTERN_BUDGET_REFUTED' if lo > budget else 'SOURCE_PATTERN_BUDGET_UNRESOLVED'


def build(engine, protocol, freeze):
    began = time.monotonic()
    old, loads = record.parents()
    cards = {c['card']['card_id']: c['card'] for c in old['cards']}
    source = {s['case']: s for s in loads['sources']}
    operators = {o['operator_id']: o for o in old['operators']}
    forms_cache, statics_cache = {}, {}
    static_trials, trials, queries, decisions = [], [], [], []
    for vi, view in enumerate(old['views']):
        op = operators[view['operator_id']]
        low, high = map(F, op['continuum_squared_frequency_interval_s_minus2'])
        omega2 = F(op['Omega_squared_s_minus2'])
        case = source.get(view['case'])
        no_load = case is None
        zero_load = case is not None and F(case['aerodynamic_force_N']) == 0
        form = mesh = None
        static_ids = {}
        if not no_load and not zero_load:
            mesh = record.mesh(cards[view['card_id']], case['aerodynamic'])
            for p in protocol['curvature_dimensions_per_cell']:
                key = view['case'], p
                if key not in forms_cache:
                    forms_cache[key] = engine.forms(mesh, p)
                form = forms_cache[key]
                st = engine.state(mesh, form, omega2, F(0))
                skey = vi, p
                statics_cache[skey] = st
                static_ids[p] = len(static_trials)
                static_trials.append({'static_id': len(static_trials), 'view': vi, 'curvature_dimension_per_cell': p,
                    'degrees_of_freedom': len(form['rhs']), 'mesh_cells': len(mesh), 'form_sha256': matrix_digest(form), **state_card(st)})
        for order in protocol['forcing_orders']:
            nu2 = F(order) ** 2 * omega2
            query = {'query_id': len(queries), 'view': vi, 'case': view['case'], 'operator_id': op['operator_id'], 'rpm': view['rpm'],
                'source_domain_status': view['inherited_domain_status'], 'forcing_order': order, 'forcing_squared_s_minus2': nu2,
                'trial_ids': [], 'relative_energy_error_interval': None}
            if no_load:
                query['status'] = 'SOURCE_SPATIAL_LOAD_NOT_SUPPLIED'
            elif zero_load:
                query['status'] = 'ZERO_AERODYNAMIC_LOAD_RELATIVE_UNDEFINED'
            elif nu2 >= low:
                query['status'] = 'NOT_BELOW_FIRST_MODE' if nu2 >= high else 'FIRST_MODE_SEPARATION_UNRESOLVED'
            else:
                query['status'] = 'CONDITIONAL_SOURCE_PATTERN_BOUND'
                intersection = [F(0), nu2 / (low - nu2)]
                for p in protocol['curvature_dimensions_per_cell']:
                    form = forms_cache[view['case'], p]
                    st = statics_cache[vi, p]
                    dy = st if nu2 == 0 else engine.state(mesh, form, omega2, nu2)
                    interval = relative(st, dy, nu2, low)
                    intersection = [max(intersection[0], interval[0]), min(intersection[1], interval[1])]
                    assert intersection[0] <= intersection[1]
                    trial_id = len(trials)
                    query['trial_ids'].append(trial_id)
                    trials.append({'trial_id': trial_id, 'query_id': query['query_id'], 'curvature_dimension_per_cell': p,
                        'static_id': static_ids[p], 'dynamic_state': state_card(dy), 'relative_error_interval': interval,
                        'intersection_through_level': list(intersection), 'coercivity_fraction': 1 - nu2 / low})
                query['relative_energy_error_interval'] = intersection
            queries.append(query)
            for budget in protocol['relative_energy_error_budgets']:
                interval = query['relative_energy_error_interval']
                status = query['status'] if interval is None else classify(*interval, F(budget))
                decisions.append({'query_id': query['query_id'], 'budget': budget, 'status': status})
        if time.monotonic() - began > protocol['phase_wall_seconds']:
            raise ValueError('registered wall cap')
    counts = {'source_views': len(old['views']), 'inherited_source_cases': len(source), 'queries': len(queries), 'budget_decisions': len(decisions),
        'static_trials': len(static_trials), 'dynamic_paired_trials': len(trials), 'forms': len(forms_cache),
        'query_statuses': dict(Counter(q['status'] for q in queries)), 'budget_statuses': dict(Counter(d['status'] for d in decisions)),
        'exact_zero_frequency_source_queries': sum(q['relative_energy_error_interval'] == [0, 0] for q in queries),
        'maximum_degrees_of_freedom': max(t['degrees_of_freedom'] for t in static_trials)}
    assert (counts['source_views'], counts['queries'], counts['budget_decisions']) == (26, 156, 468)
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'source_binding_sha256': record.sha(record.HERE / 'source-binding.json'),
        'parent_pins': record.PINS, 'views': old['views'], 'static_trials': static_trials, 'trials': trials, 'queries': queries, 'decisions': decisions, 'counts': counts,
        'harmonic_drive_is_authored': True, 'spatial_forcing': 'Inherited aerodynamic component only;constant body-load offset cancels in the incremental linear comparison.',
        'energy_norm': 'aOmega form without1/2;relative to nonzero static aerodynamic response', 'unit_roles': protocol['unit_roles'],
        'new_measurements': 0, 'physical_forcing_spectrum_identified': False, 'physical_validation': False,
        'initial_transients_or_damping_certified': False, 'native_or_consumer_admission': False, 'operating_authority': 'none'}
