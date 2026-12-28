"""Full material-viscosity matrices, transitions and exact CSV readbacks."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from math import isqrt
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/kelvin-bending-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record
import source

FREEZE = '2f566aed630e8f2ae57784971caf575655210ddbcb26d52de19a96f9d64ad088'
STUDY = '1a263d5becf38640eb7713831747d47f41a0ad6e1f097f41260f09c9a4b9859b'
AUDIT = '0f0db7a8982efb56ec22bb3241978b7408e3a0ce7b05643c72d3eb225b15ac15'


def percent(x, upper):
    y = Q(x)*100**2*10**12
    n = isqrt(y.numerator//y.denominator)
    if upper and n*n < y:
        n += 1
    a, b = divmod(n, 10**6)
    return str(a)+'.'+str(b).zfill(6)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s, a = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert s['status'] == a['status'] == 'PASS' and a['study_sha256'] == STUDY and a['counts'] == s['counts']
    source.accepted()
    queries = []
    for r in s['rows']:
        worst, best = [r[n] for n in ['worst_squared_error_interval', 'best_squared_error_interval']]
        queries.append({k: r[k] for k in ['row_id', 'parent_mass_row_id', 'query_id', 'case', 'rpm', 'operator_id',
            'inherited_domain_status', 'forcing_order', 'mass_card', 'material_card', 'separation', 'response_status']}|
            {'tau_lower_s': r['tau_interval_s'][0], 'tau_upper_s': r['tau_interval_s'][1],
             'best_squared_lower': best[0] if best else 'NA', 'best_squared_upper': best[1] if best else 'NA',
             'worst_squared_lower': worst[0] if worst else 'NA', 'worst_squared_upper': worst[1] if worst else 'NA',
             'worst_error_percent_lower': percent(worst[0], False) if worst else 'NA',
             'worst_error_percent_upper': percent(worst[1], True) if worst else 'NA',
             'floor_squared_lower': r['high_mode_floor_squared_interval'][0], 'floor_squared_upper': r['high_mode_floor_squared_interval'][1]})
    summaries = []
    for c in p['material_cards']:
        ids = {r['row_id'] for r in s['rows'] if r['material_card'] == c['id']}
        ds = [d for d in s['decisions'] if d['row_id'] in ids]
        losses = [d for d in ds if d['parent_mass_status'] == 'ROBUST_UNIFORM_BUDGET_CERTIFIED' and d['status'] != 'ROBUST_UNIFORM_BUDGET_CERTIFIED']
        old_gap = [d for d in ds if d['parent_mass_status'] == 'NOT_BELOW_FIRST_MODE']
        summaries.append({'material_card': c['id'], 'tau_interval_s': c['tau_interval_s'], 'roles': len(ds),
            'statuses': dict(Counter(d['status'] for d in ds)), 'old_certificate_losses': len(losses),
            'loss_statuses': dict(Counter(d['status'] for d in losses)),
            'loss_source_domains': dict(Counter(d['inherited_domain_status'] for d in losses)),
            'old_not_below_role_statuses': dict(Counter(d['status'] for d in old_gap)),
            'every_pair_floor_refutations': sum(d['every_pair_floor_refutation'] for d in ds),
            'some_pair_floor_refutations': sum(d['some_pair_floor_refutation'] for d in ds)})
    tables = {'kelvin-bending-operators.csv': s['operators'], 'kelvin-bending-queries.csv': queries,
        'kelvin-bending-decisions.csv': s['decisions']}
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'material_summaries': summaries, 'CSV_rows': {n: len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(r) for v in tables.values() for r in v), 'physical_material_damping_identified': False,
        'physical_validation': False, 'native_or_consumer_admission': False, 'limits': p['limits']}
    return result, {n: csv_bytes(v) for n, v in tables.items()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    r, payloads = analyze()
    payloads['kelvin-bending-analysis.json'] = record.encoded(r)
    for n, raw in payloads.items():
        if args.check:
            assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'counts': r['counts'], 'material_summaries': r['material_summaries'], 'CSV_rows': r['CSV_rows'], 'CSV_cells': r['CSV_cells']})
