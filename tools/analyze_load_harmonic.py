"""Every source role,trial and error budget with outward presentation."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/load-harmonic-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record
FREEZE = 'cc3fc8bc865823d72a120979d82b410f880cb01ab5930755cc653b0a1010e975'
STUDY = '37207591a22e6a41ef94387e6c69132319dea39d19568be1e8684e98320bbcda'
AUDIT = '5b936ad22ebf613bd944cf701f0cc38b2cf3e362a881b01ef4c5153a0d912bd4'


def display(value, upper=False):
    x = F(value) * 10**6
    q, r = divmod(x.numerator, x.denominator)
    if upper and r:
        q += 1
    return str(q // 10**6) + '.' + str(q % 10**6).zfill(6)


def csv_bytes(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    r, a = record.load(STAGE / 'results/study.json'), record.load(STAGE / 'results/audit.json')
    assert a['counts'] == r['counts'] and a['study_sha256'] == STUDY and a['status'] == r['status'] == 'PASS'
    old, _ = record.parents()
    prior = {(d['case'], d['rpm'], d['forcing_order'], d['budget']): d['status'] for d in old['decisions']}
    queries = []
    for q in r['queries']:
        interval = q['relative_energy_error_interval']
        lo, hi = interval if interval is not None else ('', '')
        queries.append({k: v for k, v in q.items() if k not in ['relative_energy_error_interval', 'trial_ids']} |
            {'trial_ids': ','.join(map(str, q['trial_ids'])), 'relative_error_low_exact': lo, 'relative_error_high_exact': hi,
             'relative_error_low_down6': '' if interval is None else display(lo), 'relative_error_high_up6': '' if interval is None else display(hi, True)})
    trials = []
    for t in r['trials']:
        state = t['dynamic_state']
        trials.append({k: t[k] for k in ['trial_id', 'query_id', 'curvature_dimension_per_cell', 'static_id', 'coercivity_fraction']} |
            {'coefficients_sha256': state['coefficients_sha256'], 'energy_and_residual_sha256': state['energy_and_residual_sha256'],
             'energy_norm_low_exact': state['energy_norm_interval'][0], 'energy_norm_high_exact': state['energy_norm_interval'][1],
             'residual_low_exact': state['residual_dual_bound_interval'][0], 'residual_high_exact': state['residual_dual_bound_interval'][1],
             'relative_error_low_exact': t['relative_error_interval'][0], 'relative_error_high_exact': t['relative_error_interval'][1],
             'intersection_low_exact': t['intersection_through_level'][0], 'intersection_high_exact': t['intersection_through_level'][1]})
    statics = []
    for t in r['static_trials']:
        statics.append({k: v for k, v in t.items() if k not in ['energy_norm_interval', 'residual_dual_bound_interval']} |
            {'energy_norm_low_exact': t['energy_norm_interval'][0], 'energy_norm_high_exact': t['energy_norm_interval'][1],
             'residual_low_exact': t['residual_dual_bound_interval'][0], 'residual_high_exact': t['residual_dual_bound_interval'][1]})
    decisions = []
    for d in r['decisions']:
        q = r['queries'][d['query_id']]
        decisions.append({**d, **{k: q[k] for k in ['case', 'rpm', 'forcing_order', 'source_domain_status']},
            'old_uniform_operator_status': prior[q['case'], q['rpm'], q['forcing_order'], d['budget']]})
    statuses = sorted(r['counts']['budget_statuses'])
    groups = []
    for stratum in ['ALL_REGISTERED_ROLES', 'SPINNING_NONZERO_SOURCE_LOAD', 'DECLARED_DOMAIN_SPINNING_NONZERO_SOURCE_LOAD']:
        for order in p['forcing_orders']:
            for budget in p['relative_energy_error_budgets']:
                selected = [d for d in decisions if d['forcing_order'] == order and d['budget'] == budget]
                if stratum != 'ALL_REGISTERED_ROLES':
                    selected = [d for d in selected if d['rpm'] and d['status'] not in ['ZERO_AERODYNAMIC_LOAD_RELATIVE_UNDEFINED', 'SOURCE_SPATIAL_LOAD_NOT_SUPPLIED']]
                if stratum == 'DECLARED_DOMAIN_SPINNING_NONZERO_SOURCE_LOAD':
                    selected = [d for d in selected if d['source_domain_status'] == 'computed_within_declared_1D_domain']
                groups.append({'stratum': stratum, 'forcing_order': order, 'budget': budget, 'roles': len(selected),
                    **{s: sum(d['status'] == s for d in selected) for s in statuses}})
    patterns = [q for q in r['queries'] if q['rpm'] and q['forcing_order'] == '1' and q['relative_energy_error_interval'] is not None]
    one_refuted = [q for q in patterns if F(q['relative_energy_error_interval'][0]) > F(1, 10)]
    one_unresolved = [q for q in patterns if F(q['relative_energy_error_interval'][0]) <= F(1, 10) < F(q['relative_energy_error_interval'][1])]
    worked = next(q for q in queries if q['case'] == 'uniform' and q['rpm'] == 1500 and q['forcing_order'] == '1')
    worked['relative_error_percent_low_down6'] = display(100 * F(worked['relative_error_low_exact']))
    worked['relative_error_percent_high_up6'] = display(100 * F(worked['relative_error_high_exact']), True)
    tables = {'load-harmonic-queries.csv': queries, 'load-harmonic-trials.csv': trials, 'load-harmonic-statics.csv': statics,
        'load-harmonic-decisions.csv': decisions, 'load-harmonic-groups.csv': groups}
    # The worked percent display is supplemental JSON;keep all query rows rectangular.
    worked = dict(worked)
    for q in queries:
        q.pop('relative_error_percent_low_down6', None)
        q.pop('relative_error_percent_high_up6', None)
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    result = {'version': record.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT},
        'counts': r['counts'], 'one_per_rev': {'spinning_nonzero_patterns': len(patterns), 'ten_percent_refuted': len(one_refuted),
            'ten_percent_unresolved': len(one_unresolved), 'unresolved_roles': [{k: q[k] for k in ['case', 'rpm', 'source_domain_status']} for q in one_unresolved]},
        'worked_uniform_1500rpm_one_per_rev': worked,
        'all_spinning_tenth_per_rev_patterns_certify_one_percent': all(F(q['relative_energy_error_interval'][1]) <= F(1, 100) for q in r['queries'] if q['rpm'] and q['forcing_order'] == '1/10' and q['relative_energy_error_interval'] is not None),
        'all_declared_domain_spinning_one_per_rev_patterns_refute_ten_percent': all(F(q['relative_energy_error_interval'][0]) > F(1, 10) for q in patterns if q['source_domain_status'] == 'computed_within_declared_1D_domain'),
        'paired_old_uniform_new_pattern_labels': dict(Counter(d['old_uniform_operator_status'] + ' -> ' + d['status'] for d in decisions)),
        'CSV': {n: {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b), 'rows': len(tables[n]), 'columns': len(tables[n][0])} for n, b in payloads.items()},
        'CSV_rows': sum(len(v) for v in tables.values()), 'CSV_cells': sum(len(row) for rows in tables.values() for row in rows),
        'limits': p['limits'], 'physical_validation': False, 'operating_authority': 'none'}
    assert len(patterns) == 14 and len(one_refuted) == 12 and len(one_unresolved) == 2
    return result, tables, payloads


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    obj, tables, payloads = analyze()
    payloads['load-harmonic-analysis.json'] = record.encoded(obj)
    for n, b in payloads.items():
        if args.check:
            if (OUT / n).read_bytes() != b:
                raise ValueError('analysis readback:' + n)
        else:
            with (OUT / n).open('xb') as stream:
                stream.write(b)
    print({'status': 'PASS', 'one_per_rev': obj['one_per_rev'], 'CSV_rows': obj['CSV_rows'], 'CSV_cells': obj['CSV_cells']})
