"""Complete damping envelopes, decisions and matched undamped comparisons."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from math import isqrt
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/modal-damping-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record
import source

FREEZE = 'a982870015b06ed7500794448b4e389713fdc41819a7c33d32f53772e20fe137'
STUDY = '532fd21fc3c187adcd4549a094c909d067fd59495520892ead128417b78540e5'
AUDIT = 'd63ef76d6397d454164efc667a146e097f99fe9a9a4003c0fbc5cb989f6d8a4d'


def percent(value, upper):
    scaled = Q(value)*100**2*10**12
    root = isqrt(scaled.numerator//scaled.denominator)
    if upper and root*root < scaled:
        root += 1
    whole, fraction = divmod(root, 10**6)
    return str(whole)+'.'+str(fraction).zfill(6)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    study, audit = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['counts'] == study['counts']
    source.accepted()
    queries = []
    for row in study['rows']:
        worst, best = row['worst_squared_error_interval'], row['best_squared_error_interval']
        queries.append({k: row[k] for k in ['row_id', 'query_id', 'case', 'rpm', 'operator_id', 'inherited_domain_status',
            'forcing_order', 'forcing_squared_s_minus2', 'damping_card', 'separation', 'positive_rate_effect']}|
            {'alpha_lower_s_minus1': row['alpha_interval_s_minus1'][0], 'alpha_upper_s_minus1': row['alpha_interval_s_minus1'][1],
             'worst_squared_error_lower': worst[0] if worst else 'NA', 'worst_squared_error_upper': worst[1] if worst else 'NA',
             'best_squared_error_lower': best[0] if best else 'NA', 'best_squared_error_upper': best[1] if best else 'NA',
             'worst_error_percent_lower': percent(worst[0], False) if worst else 'NA',
             'worst_error_percent_upper': percent(worst[1], True) if worst else 'NA'})
    groups = []
    for card in p['damping_cards']:
        chosen = [d for d in study['decisions'] if d['damping_card'] == card['id']]
        groups.append({'damping_card': card['id'], 'roles': len(chosen),
            'robust_certificates': sum(d['status'] == 'ROBUST_UNIFORM_BUDGET_CERTIFIED' for d in chosen),
            'all_rate_uniform_refutations': sum(d['status'] == 'ALL_RATE_UNIFORM_BUDGET_REFUTED' for d in chosen),
            'some_rate_uniform_refutations': sum(d['status'] == 'SOME_RATE_UNIFORM_BUDGET_REFUTED' for d in chosen),
            'unresolved': sum(d['status'] == 'UNIFORM_BUDGET_UNRESOLVED' for d in chosen),
            'not_below_first_mode': sum(d['status'] == 'NOT_BELOW_FIRST_MODE' for d in chosen),
            'old_certificates_without_new_robust_certificate': sum(d['parent_undamped_status'] == 'UNIFORM_ERROR_BUDGET_CERTIFIED' and d['status'] != 'ROBUST_UNIFORM_BUDGET_CERTIFIED' for d in chosen)})
    tables = {'modal-damping-queries.csv': queries, 'modal-damping-decisions.csv': study['decisions'], 'modal-damping-groups.csv': groups}
    losses = [d for d in study['decisions'] if d['parent_undamped_status'] == 'UNIFORM_ERROR_BUDGET_CERTIFIED' and d['status'] != 'ROBUST_UNIFORM_BUDGET_CERTIFIED']
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': study['counts'], 'groups': groups, 'lost_robust_certificates': losses,
        'lost_robust_certificate_statuses': dict(Counter(d['status'] for d in losses)),
        'CSV_rows': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows),
        'physical_damping_identified': False, 'actual_source_load_error_identified': False,
        'physical_validation': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'limits': p['limits']}
    return result, {name: csv_bytes(rows) for name, rows in tables.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result, payloads = analyze()
    payloads['modal-damping-analysis.json'] = record.encoded(result)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'counts': result['counts'], 'groups': result['groups'],
           'CSV_rows': result['CSV_rows'], 'CSV_cells': result['CSV_cells']})
