"""All accepted spectral/forcing roles, with complete damping-rate intervals."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source

PARITY = {'UNIFORM_ERROR_BUDGET_CERTIFIED': 'ROBUST_UNIFORM_BUDGET_CERTIFIED',
          'UNIFORM_ERROR_BUDGET_REFUTED': 'ALL_RATE_UNIFORM_BUDGET_REFUTED',
          'UNIFORM_ERROR_BUDGET_UNRESOLVED': 'UNIFORM_BUDGET_UNRESOLVED',
          'NOT_BELOW_FIRST_MODE': 'NOT_BELOW_FIRST_MODE'}


def run(pin, p):
    rows, decisions = [], []
    queries = source.queries()
    parity = 0
    for query in queries:
        for card in p['damping_cards']:
            result = kernel.enclose(query['continuum_squared_frequency_interval_s_minus2'], query['forcing_squared_s_minus2'], card['alpha_interval_s_minus1'])
            row_id = len(rows)
            rows.append({'row_id': row_id, **{k: v for k, v in query.items() if k != 'parent_decisions'},
                         'damping_card': card['id'], 'alpha_interval_s_minus1': card['alpha_interval_s_minus1'], **result})
            for old, budget in zip(query['parent_decisions'], p['relative_energy_error_budgets'], strict=True):
                if old['budget'] != budget:
                    raise ValueError('old budget identity')
                status = kernel.decision(result, budget)
                if card['id'] == 'undamped':
                    if status != PARITY[old['status']]:
                        raise ValueError('undamped decision parity')
                    if old['error_norm_interval'] is not None:
                        expected = [Q(v)**2 for v in old['error_norm_interval']]
                        if result['worst_squared_error_interval'] != expected or result['best_squared_error_interval'] != expected:
                            raise ValueError('undamped exact squared interval parity')
                    parity += 1
                decisions.append({'row_id': row_id, 'query_id': query['query_id'], 'damping_card': card['id'], 'budget': budget,
                    'status': status, 'parent_undamped_status': old['status'], 'inherited_domain_status': query['inherited_domain_status']})
    counts = {'source_views': 26, 'source_operator_speed_pairs': 17, 'source_queries': len(queries),
        'damping_cards': len(p['damping_cards']), 'query_card_roles': len(rows), 'budget_roles': len(decisions),
        'parent_undamped_decisions_reproduced': parity, 'decision_statuses': dict(Counter(d['status'] for d in decisions)),
        'separation_statuses': dict(Counter(r['separation'] for r in rows)),
        'source_query_positive_rate_effects': dict(Counter(r['positive_rate_effect'] for r in rows if r['damping_card'] == 'undamped'))}
    if (len(queries), len(rows), len(decisions), parity) != (156, 624, 1872, 468):
        raise ValueError('complete registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'counts': counts, 'rows': rows, 'decisions': decisions, 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        'new_measurements': 0, 'new_beam_or_eigenvalue_solve': False, 'physical_damping_identified': False,
        'actual_source_load_error_identified': False, 'initial_transient_certified': False,
        'source_domains_reclassified': False, 'native_or_consumer_admission': False, 'physical_validation': False,
        'operating_authority': 'none'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    protocol = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, protocol)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
