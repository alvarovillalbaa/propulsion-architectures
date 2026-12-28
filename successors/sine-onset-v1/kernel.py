"""Sine-onset mass-norm bounds, RMS identities and inherited state reconstruction."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import time
import record


def root(q):
    assert q >= 0
    scale = 2**80
    n = isqrt(q.numerator*scale*scale//q.denominator)
    lo = F(n, scale)
    return [lo, lo if lo*lo == q else F(n+1, scale)]


def uniform_squared(nu2, lam):
    assert 0 < nu2 < lam
    return nu2*(lam+nu2)/(lam-nu2)**2


def mass_interval(mass2, old_static, old_dynamic, nu2, ell):
    assert 0 < nu2 < ell and mass2 > 0
    sl, sh = map(F, old_static['energy_norm_interval'])
    r0 = F(old_static['residual_dual_bound_interval'][1])
    su = root(sh*sh+r0*r0)[1]
    c = 1-nu2/ell
    errorK = F(old_dynamic['residual_dual_bound_interval'][1])/c
    errorM = errorK/root(ell)[0]
    ml, mh = root(mass2)
    nu = root(nu2)
    assert sl > 0
    return [nu[0]*max(F(0), ml-errorM)/su, nu[1]*(mh+errorM)/sl]


def rms(part, transient, nu2, ell):
    a, b = map(F, part)
    c, d = transient
    low = max(a, root(a*a+c*c)[0])
    high = min(root(b*b+d*d)[1], root(uniform_squared(nu2, ell))[1])
    assert 0 <= low <= high
    return [low, high]


def classify(interval, budget):
    a, b = interval
    return 'SOURCE_SINE_RMS_BUDGET_CERTIFIED' if b <= budget else 'SOURCE_SINE_RMS_BUDGET_REFUTED' if a > budget else 'SOURCE_SINE_RMS_BUDGET_UNRESOLVED'


def execute(p):
    began = time.monotonic()
    old, dyn, loads = record.parents()
    engine = record.engine('primary')
    cards = {r['card']['card_id']: r['card'] for r in dyn['cards']}
    operators = {r['operator_id']: r for r in dyn['operators']}
    source = {r['case']: r for r in loads['sources']}
    forms, forms_rows = {}, []
    trials, queries, decisions = [], [], []
    old_decisions = {(r['query_id'], r['budget']): r['status'] for r in old['decisions']}
    for q in old['queries']:
        nu2 = F(q['forcing_squared_s_minus2'])
        op = operators[q['operator_id']]
        ell, upper = map(F, op['continuum_squared_frequency_interval_s_minus2'])
        row = {k: q[k] for k in ['query_id', 'view', 'case', 'operator_id', 'rpm', 'source_domain_status', 'forcing_order', 'forcing_squared_s_minus2']}
        row.update(accepted_particular_interval=q['relative_energy_error_interval'], rms_interval=None, onset_component_interval=None,
            all_time_error_over_static_amplitude_upper=None, uniform_worst_RMS_reference=None, trial_ids=[])
        if q['status'] != 'CONDITIONAL_SOURCE_PATTERN_BOUND':
            row['status'] = q['status']
        elif nu2 == 0:
            row['status'] = 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED'
        else:
            assert 0 < nu2 < ell <= upper
            row['status'] = 'CONDITIONAL_SOURCE_SINE_RMS_BOUND'
            view = old['views'][q['view']]
            mesh = record.legacy_io().mesh(cards[view['card_id']], source[q['case']]['aerodynamic'])
            omega2 = F(op['Omega_squared_s_minus2'])
            intersection = [F(0), root(nu2*ell)[1]/(ell-nu2)]
            for old_id in q['trial_ids']:
                inherited = old['trials'][old_id]
                static = old['static_trials'][inherited['static_id']]
                dimension = inherited['curvature_dimension_per_cell']
                key = q['case'], dimension
                if key not in forms:
                    forms[key] = engine.forms(mesh, dimension)
                    forms_rows.append({'case': q['case'], 'curvature_dimension_per_cell': dimension,
                        'form_sha256': record.form_digest(forms[key]), 'degrees_of_freedom': len(forms[key]['rhs'])})
                form = forms[key]
                assert record.form_digest(form) == static['form_sha256']
                st = engine.state(mesh, form, omega2, nu2)
                record.state_identity(st, inherited['dynamic_state'])
                mass2 = sum(st['x'][i]*form['M'][i][j]*st['x'][j] for i in range(len(st['x'])) for j in range(len(st['x'])))
                assert mass2 > 0
                interval = mass_interval(mass2, static, inherited['dynamic_state'], nu2, ell)
                intersection = [max(intersection[0], interval[0]), min(intersection[1], interval[1])]
                assert intersection[0] <= intersection[1]
                row['trial_ids'].append(len(trials))
                trials.append({'trial_id': len(trials), 'query_id': q['query_id'], 'parent_trial_id': old_id,
                    'parent_static_id': inherited['static_id'], 'curvature_dimension_per_cell': dimension,
                    'form_sha256': static['form_sha256'], 'coefficients_sha256': record.digest(st['x']),
                    'energy_and_residual_sha256': record.digest([st['norm2'], st['residual2']]),
                    'mass_norm_squared_sha256': record.digest([mass2]), 'mass_norm_interval': root(mass2),
                    'onset_component_interval': interval, 'intersection_through_level': list(intersection)})
                assert time.monotonic()-began < p['phase_wall_seconds']
            row['onset_component_interval'] = intersection
            row['rms_interval'] = rms(q['relative_energy_error_interval'], intersection, nu2, ell)
            row['all_time_error_over_static_amplitude_upper'] = F(q['relative_energy_error_interval'][1])+intersection[1]
            row['uniform_worst_RMS_reference'] = [root(uniform_squared(nu2, upper))[0], root(uniform_squared(nu2, ell))[1]]
        queries.append(row)
        for cap in p['relative_RMS_budgets']:
            status = row['status'] if row['rms_interval'] is None else classify(row['rms_interval'], F(cap))
            old_status = old_decisions[q['query_id'], cap]
            decisions.append({'query_id': q['query_id'], 'budget': cap, 'status': status, 'accepted_particular_status': old_status,
                'old_particular_pass_new_RMS_refutation': old_status == 'SOURCE_PATTERN_BUDGET_CERTIFIED' and status == 'SOURCE_SINE_RMS_BUDGET_REFUTED',
                'old_zero_frequency_identity_is_not_a_RMS_pass': old_status == 'SOURCE_PATTERN_BUDGET_CERTIFIED' and row['status'] == 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED'})
    counts = {'source_views': len(old['views']), 'queries': len(queries), 'budget_roles': len(decisions), 'forms': len(forms_rows),
        'new_mass_norm_certificates': len(trials), 'query_statuses': dict(Counter(q['status'] for q in queries)),
        'budget_statuses': dict(Counter(r['status'] for r in decisions)),
        'old_particular_pass_new_RMS_refutations': sum(r['old_particular_pass_new_RMS_refutation'] for r in decisions),
        'old_zero_frequency_identities_not_RMS_passes': sum(r['old_zero_frequency_identity_is_not_a_RMS_pass'] for r in decisions),
        'maximum_degrees_of_freedom': max(r['degrees_of_freedom'] for r in forms_rows)}
    assert (len(queries), len(decisions), len(trials), len(forms_rows)) == (156, 468, 126, 21)
    return {'status': 'PASS', 'version': record.VERSION, 'parent_pins': record.PINS, 'views': old['views'], 'forms': forms_rows,
        'trials': trials, 'queries': queries, 'decisions': decisions, 'counts': counts, 'limits': p['limits'],
        'RMS_identity': p['RMS_identity'], 'initial_state': p['initial_state'], 'unit_roles': p['unit_roles']}
