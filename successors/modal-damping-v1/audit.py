"""Normalized independent phasor arithmetic; no primary solver import."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record
import source


def need(value, message):
    if not value:
        raise ValueError(message)


def normalized(lam, forcing, rate):
    lam, forcing, rate = map(Q, (lam, forcing, rate))
    need(lam > forcing >= 0 and rate >= 0, 'normalized subcritical domain')
    x = forcing/lam
    damping = rate**2*forcing/lam**2
    return (x*x+damping)/((1-x)**2+damping)


def enclosure(interval, forcing, rates):
    low, high = map(Q, interval)
    t = Q(forcing)
    a, b = map(Q, rates)
    need(0 < low <= high and t >= 0 and 0 <= a <= b, 'source interval domain')
    if t >= high:
        separation = 'NOT_BELOW_FIRST_MODE'
    elif t >= low:
        separation = 'SEPARATION_UNRESOLVED'
    else:
        separation = 'PROVEN_BELOW_FIRST_MODE'
    if separation != 'PROVEN_BELOW_FIRST_MODE':
        return {'separation': separation, 'worst_squared_error_interval': None,
            'best_squared_error_interval': None, 'positive_rate_effect': 'UNAVAILABLE'}
    # Build one interval per endpoint, then envelope maximum/minimum functions.
    endpoint_bounds = [[normalized(high, t, rate), normalized(low, t, rate)] for rate in [a, b]]
    worst = [max(e[j] for e in endpoint_bounds) for j in [0, 1]]
    best = [min(e[j] for e in endpoint_bounds) for j in [0, 1]]
    sign_low, sign_high = low-2*t, high-2*t
    if t == 0:
        effect = 'STATIC_FREQUENCY_IDENTITY'
    elif sign_low > 0:
        effect = 'INCREASES_FOR_POSITIVE_RATE'
    elif sign_high < 0:
        effect = 'DECREASES_FOR_POSITIVE_RATE'
    elif sign_low == sign_high == 0:
        effect = 'INDEPENDENT_ERROR_ONE'
    else:
        effect = 'EFFECT_SIGN_UNRESOLVED'
    return {'separation': separation, 'worst_squared_error_interval': worst,
            'best_squared_error_interval': best, 'positive_rate_effect': effect}


def classify(row, budget):
    if row['separation'] != 'PROVEN_BELOW_FIRST_MODE':
        return row['separation']
    limit = Q(budget)*Q(budget)
    lower_best = row['best_squared_error_interval'][0]
    lower_worst, upper_worst = row['worst_squared_error_interval']
    if upper_worst <= limit:
        return 'ROBUST_UNIFORM_BUDGET_CERTIFIED'
    if lower_best > limit:
        return 'ALL_RATE_UNIFORM_BUDGET_REFUTED'
    if lower_worst > limit:
        return 'SOME_RATE_UNIFORM_BUDGET_REFUTED'
    return 'UNIFORM_BUDGET_UNRESOLVED'


def verify(report, pin, study_sha):
    p = record.checked(pin)
    need(not any(n in sys.modules for n in ['kernel', 'study']), 'new primary module imported')
    need(report['status'] == 'PASS' and report['version'] == record.VERSION and report['freeze_sha256'] == pin, 'header')
    need(report['parent_pins'] == source.PINS and report['unit_roles'] == p['unit_roles'] and report['limits'] == p['limits'], 'source/units/limits')
    need(type(report['new_measurements']) is int and report['new_measurements'] == 0 and report['operating_authority'] == 'none', 'source/authority')
    flags = ['new_beam_or_eigenvalue_solve', 'physical_damping_identified', 'actual_source_load_error_identified',
             'initial_transient_certified', 'source_domains_reclassified', 'native_or_consumer_admission', 'physical_validation']
    for name in flags:
        need(report[name] is False, 'unsupported claim:'+name)
    queries = source.queries()
    expected_rows, expected_decisions = [], []
    parity = 0
    for query in queries:
        for card in p['damping_cards']:
            bound = enclosure(query['continuum_squared_frequency_interval_s_minus2'], query['forcing_squared_s_minus2'], card['alpha_interval_s_minus1'])
            rid = len(expected_rows)
            expected_rows.append({'row_id': rid, **{k: v for k, v in query.items() if k != 'parent_decisions'},
                'damping_card': card['id'], 'alpha_interval_s_minus1': card['alpha_interval_s_minus1'], **bound})
            for old in query['parent_decisions']:
                status = classify(bound, old['budget'])
                expected_decisions.append({'row_id': rid, 'query_id': query['query_id'], 'damping_card': card['id'], 'budget': old['budget'],
                    'status': status, 'parent_undamped_status': old['status'], 'inherited_domain_status': query['inherited_domain_status']})
                if card['id'] == 'undamped':
                    mapping = {'UNIFORM_ERROR_BUDGET_CERTIFIED': 'ROBUST_UNIFORM_BUDGET_CERTIFIED',
                        'UNIFORM_ERROR_BUDGET_REFUTED': 'ALL_RATE_UNIFORM_BUDGET_REFUTED',
                        'UNIFORM_ERROR_BUDGET_UNRESOLVED': 'UNIFORM_BUDGET_UNRESOLVED', 'NOT_BELOW_FIRST_MODE': 'NOT_BELOW_FIRST_MODE'}
                    need(status == mapping[old['status']], 'old undamped decision parity')
                    if old['error_norm_interval'] is not None:
                        expected = [Q(e)*Q(e) for e in old['error_norm_interval']]
                        need(bound['worst_squared_error_interval'] == bound['best_squared_error_interval'] == expected, 'old exact interval parity')
                    parity += 1
    need(report['rows'] == record.pack(expected_rows), 'complete damping/spectral rows')
    need(report['decisions'] == expected_decisions, 'complete budget decisions')
    counts = {'source_views': 26, 'source_operator_speed_pairs': 17, 'source_queries': len(queries),
        'damping_cards': len(p['damping_cards']), 'query_card_roles': len(expected_rows), 'budget_roles': len(expected_decisions),
        'parent_undamped_decisions_reproduced': parity, 'decision_statuses': dict(Counter(d['status'] for d in expected_decisions)),
        'separation_statuses': dict(Counter(r['separation'] for r in expected_rows)),
        'source_query_positive_rate_effects': dict(Counter(r['positive_rate_effect'] for r in expected_rows if r['damping_card'] == 'undamped'))}
    need(report['counts'] == counts and (len(expected_rows), len(expected_decisions), parity) == (624, 1872, 468), 'whole matrix counts')
    need(set(report) == {'version', 'status', 'freeze_sha256', 'parent_pins', 'counts', 'rows', 'decisions', 'unit_roles', 'limits',
        'new_measurements', 'operating_authority', *flags}, 'whole report schema')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': counts, 'query_card_rows_rebuilt': len(expected_rows), 'budget_rows_rebuilt': len(expected_decisions),
        'old_spectral_and_Ritz_proofs_reused_in_place': True, 'primary_kernel_imported': False,
        'shared_Fraction_source_and_written_theory': True, 'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    args = parser.parse_args()
    need(record.sha(record.HERE/'results/study.json') == args.study_sha256, 'external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = verify(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
