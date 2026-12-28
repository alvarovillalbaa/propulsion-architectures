"""Complete exact tradeoff/query tables and source-bound presentation."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/curve-compatibility-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import record
FREEZE = '250ac8b78a88a34bd4f98dc7cd7ae41e74aed0524d8e1b0948c03cb8dd8c4e9d'
STUDY = '76d033184d3d397b7ef3c1228f6bc15ea453d6715c4427d28fb559e54d0781dc'
AUDIT = '1c9b01257c185d750bb3c24b9d30cc7a3862c4051614e25f0443cd6b8e05623f'


def display(value, digits=6):
    value = Q(value); scale = 10**digits
    def shown(n):
        return ('-' if n < 0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(digits)
    return [shown((value*scale).__floor__()), shown((value*scale).__ceil__())]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    report = record.load(STAGE / 'results/study.json'); audit = record.load(STAGE / 'results/audit.json')
    assert audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['summary'] == report['summary']
    segments, samples, budgets, pooled = [], [], [], []
    for f in report['families']:
        for k, s in enumerate(f['curve']):
            segments.append({'family': f['id'], 'segment': k, 'L_lo_exact': s['L_lo'], 'L_hi_exact': s['L_hi'] or 'INFINITY',
                'epsilon_intercept_exact': s['a'], 'epsilon_slope_exact': s['b'], 'witness_lower': s['witness'][0] if s['witness'] else '',
                'witness_upper': s['witness'][1] if s['witness'] else ''})
        for q in f['samples']:
            shown = display(q['epsilon'])
            samples.append({'family': f['id'], 'L_exact': q['L'], 'epsilon_exact': q['epsilon'], 'epsilon_lo_outward': shown[0],
                'epsilon_hi_outward': shown[1], 'witness_lower': q['witness'][0] if q['witness'] else '', 'witness_upper': q['witness'][1] if q['witness'] else '',
                'primal_values_count': len(q['values'])})
        for q in f['budgets']:
            shown = display(q['minimum_L']) if q['minimum_L'] is not None else ['', '']
            budgets.append({'family': f['id'], 'epsilon_exact': q['epsilon'], 'status': q['status'],
                'minimum_L_exact': q['minimum_L'] if q['minimum_L'] is not None else '', 'minimum_L_lo_outward': shown[0],
                'minimum_L_hi_outward': shown[1], 'witness_lower': q['witness'][0] if q['witness'] else '', 'witness_upper': q['witness'][1] if q['witness'] else ''})
        if f['cohort'] == 'POOLED':
            floor = f['curve'][-1]['a']; query = next(s for s in f['samples'] if Q(s['L']) == Q(1, 5))
            budget = next(q for q in f['budgets'] if Q(q['epsilon']) == Q(1, 1000))
            pooled.append({'propeller': f['propeller'], 'channel': f['channel'], 'shape': f['shape'], 'floor_exact': floor,
                'epsilon_at_L_one_fifth_exact': query['epsilon'], 'minimum_L_at_epsilon_one_thousandth': budget['minimum_L'], 'budget_status': budget['status'],
                'floor_witness': f['curve'][-1]['witness'], 'floor_display': display(floor), 'epsilon_display': display(query['epsilon'])})
    tables = {'curve-compatibility-segments.csv': segments, 'curve-compatibility-slopes.csv': samples,
        'curve-compatibility-budgets.csv': budgets, 'curve-compatibility-pooling.csv': report['pooling_comparisons']}
    raw = {}
    for name, rows in tables.items():
        out = io.StringIO(newline=''); writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); raw[name] = out.getvalue().encode()
    analysis = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': report['summary'], 'pooled_summary': pooled, 'CSV_rows': {n: len(rows) for n, rows in tables.items()},
        'CSV_sha256': {n: hashlib.sha256(data).hexdigest() for n, data in raw.items()},
        'source_files_reused_in_place': 6, 'new_downloads': 0, 'physical_validation': False,
        'continuous_tradeoff_certificates_not_only_cap_samples': True, 'all_impossible_budgets_retained': True,
        'J_centers_are_fixed_model_coordinates': True, 'limits': report['limits']}
    return analysis, tables, raw


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    analysis, tables, raw = analyze()
    for name, data in raw.items():
        if args.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as stream:
                stream.write(data)
    target = OUT / 'curve-compatibility-analysis.json'
    if args.check:
        assert target.read_bytes() == record.encoded(analysis)
    else:
        record.write(target, analysis)
    print({'status': 'PASS', 'CSV_rows': analysis['CSV_rows'], 'summary': analysis['summary']})
