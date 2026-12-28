"""Complete exact coordinate/quantifier tables and outward presentation."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/coordinate-boxes-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import record
FREEZE = '8d2c1b60918933ac7ee6d21e09630a378507299bd82dab243d6b62a4b53c6f95'
STUDY = '400b1356640402edf6d743f43031d4e02614f1d3fff068102a57958ab0eba1ce'
AUDIT = '239a94332559256a633df6b953ac02f218142ec3e1c2d109baca730ef91ba857'


def display(value, digits=6):
    q = Q(value); scale = 10**digits
    def shown(n):
        return ('-' if n < 0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(digits)
    return [shown((q*scale).__floor__()), shown((q*scale).__ceil__())]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    report = record.load(STAGE / 'results/study.json'); audit = record.load(STAGE / 'results/audit.json')
    assert audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and audit['summary'] == report['summary']
    queries, budgets, orders, assignments, pooled, dependent, gaps = [], [], [], [], [], [], []
    for f in report['families']:
        for q in f['queries']:
            best, worst = display(q['best_epsilon']), display(q['worst_epsilon'])
            gap = str(Q(q['best_epsilon'])-Q(q['pairwise_optimistic_lower']))
            queries.append({'family': f['id'], 'L': q['L'], 'pairwise_lower_exact': q['pairwise_optimistic_lower'],
                'best_exact': q['best_epsilon'], 'center_exact': q['fixed_center_epsilon'], 'worst_exact': q['worst_epsilon'],
                'best_lo_outward': best[0], 'best_hi_outward': best[1], 'worst_lo_outward': worst[0], 'worst_hi_outward': worst[1],
                'joint_minus_pairwise_exact': gap, 'orders': len(q['order_certificates']), 'chosen_order': q['best_order_index']})
            if Q(gap) > 0:
                gaps.append({'family': f['id'], 'L': q['L'], 'pairwise_lower': q['pairwise_optimistic_lower'], 'best': q['best_epsilon'], 'gap': gap})
            for d in q['budget_decisions']:
                row = {'family': f['id'], 'L': q['L'], 'epsilon': d['epsilon'], 'status': d['status'], 'parent_fixed_compatible': d['parent_fixed_compatible']}
                budgets.append(row)
                if d['status'] == 'COORDINATE_DEPENDENT':
                    dependent.append(row)
            for index, c in enumerate(q['order_certificates']):
                orders.append({'family': f['id'], 'L': q['L'], 'order_index': index, 'epsilon_exact': c['epsilon'],
                    'cycle_updates': c['cycle_updates'], 'active_cycle_edges': len(c['dual_cycle'] or []), 'chosen': index == q['best_order_index']})
                for name, x, y in zip(c['order'], c['coordinates'], c['values'], strict=True):
                    assignments.append({'family': f['id'], 'L': q['L'], 'role': 'ORDER', 'order_index': index,
                        'observation_id': name, 'x_exact': x, 'y_exact': y, 'epsilon_exact': c['epsilon']})
            for name, x, y in zip(f['observation_ids'], q['worst_coordinates'], q['worst_values'], strict=True):
                assignments.append({'family': f['id'], 'L': q['L'], 'role': 'WORST', 'order_index': '',
                    'observation_id': name, 'x_exact': x, 'y_exact': y, 'epsilon_exact': q['worst_epsilon']})
            if f['cohort'] == 'POOLED' and Q(q['L']) == Q(1, 5):
                d = next(x for x in q['budget_decisions'] if Q(x['epsilon']) == Q(1, 200))
                pooled.append({'propeller': f['propeller'], 'channel': f['channel'], 'shape': f['shape'], 'best_exact': q['best_epsilon'],
                    'center_exact': q['fixed_center_epsilon'], 'worst_exact': q['worst_epsilon'], 'best_display': best,
                    'center_display': display(q['fixed_center_epsilon']), 'worst_display': worst, 'budget_one_two_hundredth_status': d['status']})
    tables = {'coordinate-boxes-queries.csv': queries, 'coordinate-boxes-budgets.csv': budgets,
              'coordinate-boxes-orders.csv': orders, 'coordinate-boxes-assignments.csv': assignments}
    raw = {}
    for name, rows in tables.items():
        out = io.StringIO(newline=''); writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); raw[name] = out.getvalue().encode()
    analysis = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': report['summary'], 'pooled_at_L_one_fifth': pooled, 'coordinate_dependent_decisions': dependent, 'joint_over_pairwise_cases': gaps,
        'CSV_rows': {n: len(rows) for n, rows in tables.items()}, 'CSV_sha256': {n: hashlib.sha256(data).hexdigest() for n, data in raw.items()},
        'source_files_reused_in_place': 6, 'new_downloads': 0, 'physical_validation': False,
        'robust_quantifier': 'forall_coordinate_vector_exists_function', 'one_shared_CT_CP_coordinate_assignment': False, 'limits': report['limits']}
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
    target = OUT / 'coordinate-boxes-analysis.json'
    if args.check:
        assert target.read_bytes() == record.encoded(analysis)
    else:
        record.write(target, analysis)
    print({'status': 'PASS', 'CSV_rows': analysis['CSV_rows'], 'summary': analysis['summary']})
