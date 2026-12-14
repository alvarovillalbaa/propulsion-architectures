"""Separate quadrature/reverse solves and integer-Newton RMS certificate audit."""
import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import json
import sys
import time
import record


def square_root(q):
    assert q >= 0
    s = 2**80
    value = q.numerator*s*s//q.denominator
    n = 0 if not value else 1 << ((value.bit_length()+1)//2)
    if value:
        while True:
            next_n = (n+value//n)//2
            if next_n >= n:
                break
            n = next_n
    lo = F(n, s)
    hi = lo if lo*lo == q else F(n+1, s)
    assert lo*lo <= q <= hi*hi and hi-lo <= F(1, s)
    return [lo, hi]


def uniform(nu2, lam):
    assert 0 < nu2 < lam
    ratio = nu2/lam
    return square_root((ratio+ratio*ratio)/(1-ratio)**2)


def onset_bounds(mass2, static, dynamic, nu2, ell):
    assert 0 < nu2 < ell and mass2 > 0
    en0 = list(map(F, static['energy_norm_interval']))
    r0 = F(static['residual_dual_bound_interval'][1])
    denominator_high = square_root(en0[1]**2+r0**2)[1]
    residual = F(dynamic['residual_dual_bound_interval'][1])
    fraction = (ell-nu2)/ell
    mass_error = (residual/fraction)/square_root(ell)[0]
    mass = square_root(mass2)
    frequency = square_root(nu2)
    return [frequency[0]*max(F(0), mass[0]-mass_error)/denominator_high,
        frequency[1]*(mass[1]+mass_error)/en0[0]]


def rms_bounds(part, onset, nu2, ell):
    pl, ph = map(F, part)
    sl, sh = onset
    lo = max(pl, square_root(pl*pl+sl*sl)[0])
    hi = min(square_root(ph*ph+sh*sh)[1], uniform(nu2, ell)[1])
    assert lo <= hi
    return [lo, hi]


def verify(d, p):
    forbidden = {record.HERE/'kernel.py', record.HERE/'study.py', record.PARENT/'model.py'}
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values()))
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['parent_pins'] == record.PINS
    assert all(d[k] == p[k] for k in ['limits', 'RMS_identity', 'initial_state', 'unit_roles'])
    old, dyn, loads = record.parents()
    assert d['views'] == old['views'] and len(d['queries']) == 156 and len(d['decisions']) == 468 and len(d['trials']) == 126 and len(d['forms']) == 21
    numerical = record.engine('audit')
    ops = {v['operator_id']: v for v in dyn['operators']}
    cards = {v['card']['card_id']: v['card'] for v in dyn['cards']}
    patterns = {v['case']: v for v in loads['sources']}
    forms, form_rows = {}, []
    ti = di = 0
    old_decisions = {(v['query_id'], v['budget']): v['status'] for v in old['decisions']}
    for row, q in zip(d['queries'], old['queries'], strict=True):
        assert all(row[k] == q[k] for k in ['query_id', 'view', 'case', 'operator_id', 'rpm', 'source_domain_status', 'forcing_order', 'forcing_squared_s_minus2'])
        assert row['accepted_particular_interval'] == q['relative_energy_error_interval']
        nu2 = F(q['forcing_squared_s_minus2'])
        operator = ops[q['operator_id']]
        low, high = map(F, operator['continuum_squared_frequency_interval_s_minus2'])
        expected_ids = []
        if q['status'] != 'CONDITIONAL_SOURCE_PATTERN_BOUND':
            assert row['status'] == q['status']
            interval = None
        elif nu2 == 0:
            assert row['status'] == 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED'
            interval = None
        else:
            assert row['status'] == 'CONDITIONAL_SOURCE_SINE_RMS_BOUND' and 0 < nu2 < low <= high
            view = old['views'][q['view']]
            mesh = record.legacy_io().mesh(cards[view['card_id']], patterns[q['case']]['aerodynamic'])
            omega2 = F(operator['Omega_squared_s_minus2'])
            onset = [F(0), square_root(nu2*low)[1]/(low-nu2)]
            for old_id in q['trial_ids']:
                prior = old['trials'][old_id]
                static = old['static_trials'][prior['static_id']]
                dimension = prior['curvature_dimension_per_cell']
                key = (q['case'], dimension)
                if key not in forms:
                    forms[key] = numerical.forms(mesh, dimension)
                    form_rows.append({'case': q['case'], 'curvature_dimension_per_cell': dimension,
                        'form_sha256': record.form_digest(forms[key]), 'degrees_of_freedom': len(forms[key]['rhs'])})
                form = forms[key]
                assert record.form_digest(form) == static['form_sha256']
                state = numerical.state(mesh, form, omega2, nu2)
                record.state_identity(state, prior['dynamic_state'])
                # Independent cell quadrature already assembled M; contract its exact entries.
                Mx = [sum(v*x for v, x in zip(matrow, state['x'])) for matrow in form['M']]
                mass2 = sum(v*x for v, x in zip(Mx, state['x']))
                bounds = onset_bounds(mass2, static, prior['dynamic_state'], nu2, low)
                onset = [max(onset[0], bounds[0]), min(onset[1], bounds[1])]
                assert onset[0] <= onset[1]
                expected = {'trial_id': ti, 'query_id': q['query_id'], 'parent_trial_id': old_id,
                    'parent_static_id': prior['static_id'], 'curvature_dimension_per_cell': dimension,
                    'form_sha256': static['form_sha256'], 'coefficients_sha256': record.digest(state['x']),
                    'energy_and_residual_sha256': record.digest([state['norm2'], state['residual2']]),
                    'mass_norm_squared_sha256': record.digest([mass2]), 'mass_norm_interval': square_root(mass2),
                    'onset_component_interval': bounds, 'intersection_through_level': list(onset)}
                assert d['trials'][ti] == record.pack(expected)
                expected_ids.append(ti)
                ti += 1
                assert time.monotonic()-began < p['phase_wall_seconds']
            interval = rms_bounds(q['relative_energy_error_interval'], onset, nu2, low)
            assert row['onset_component_interval'] == record.pack(onset) and row['rms_interval'] == record.pack(interval)
            assert F(row['all_time_error_over_static_amplitude_upper']) == F(q['relative_energy_error_interval'][1])+onset[1]
            assert row['uniform_worst_RMS_reference'] == record.pack([uniform(nu2, high)[0], uniform(nu2, low)[1]])
        if interval is None:
            assert all(row[k] is None for k in ['rms_interval', 'onset_component_interval', 'all_time_error_over_static_amplitude_upper', 'uniform_worst_RMS_reference'])
        assert row['trial_ids'] == expected_ids
        for cap in p['relative_RMS_budgets']:
            if interval is None:
                status = row['status']
            else:
                status = 'SOURCE_SINE_RMS_BUDGET_CERTIFIED' if interval[1] <= F(cap) else 'SOURCE_SINE_RMS_BUDGET_REFUTED' if interval[0] > F(cap) else 'SOURCE_SINE_RMS_BUDGET_UNRESOLVED'
            old_status = old_decisions[q['query_id'], cap]
            assert d['decisions'][di] == {'query_id': q['query_id'], 'budget': cap, 'status': status, 'accepted_particular_status': old_status,
                'old_particular_pass_new_RMS_refutation': old_status == 'SOURCE_PATTERN_BUDGET_CERTIFIED' and status == 'SOURCE_SINE_RMS_BUDGET_REFUTED',
                'old_zero_frequency_identity_is_not_a_RMS_pass': old_status == 'SOURCE_PATTERN_BUDGET_CERTIFIED' and row['status'] == 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED'}
            di += 1
    assert ti == 126 and di == 468 and d['forms'] == form_rows
    counts = {'source_views': 26, 'queries': 156, 'budget_roles': 468, 'forms': len(form_rows), 'new_mass_norm_certificates': ti,
        'query_statuses': dict(Counter(q['status'] for q in d['queries'])), 'budget_statuses': dict(Counter(r['status'] for r in d['decisions'])),
        'old_particular_pass_new_RMS_refutations': sum(r['old_particular_pass_new_RMS_refutation'] for r in d['decisions']),
        'old_zero_frequency_identities_not_RMS_passes': sum(r['old_zero_frequency_identity_is_not_a_RMS_pass'] for r in d['decisions']),
        'maximum_degrees_of_freedom': max(r['degrees_of_freedom'] for r in form_rows)}
    assert d['counts'] == counts
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.hashlib.sha256(record.encoded(d)).hexdigest(), 'counts': counts,
        'primary_kernel_or_old_primary_model_imported': False, 'separate_frozen_quadrature_kernel_reused': True,
        'new_mass_norms_independently_reconstructed': ti, 'old_state_hashes_reconciled': ti,
        'old_source_conversion_and_written_theory_shared': True, 'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    assert record.sha(record.HERE/'results/study.json') == a.study_sha256
    if a.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': a.freeze_sha256, 'study_sha256': a.study_sha256, 'preserve_on_failure': True})
    d = verify(record.load(record.HERE/'results/study.json'), p)
    target = record.HERE/'results/audit.json'
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert record.sha(target) == a.audit_sha256 and target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'counts': d['counts']}))
