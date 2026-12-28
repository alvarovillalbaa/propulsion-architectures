"""Complete shared-coordinate primals,query/budget tables and null-result readout."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/shared-coordinates-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import record
FREEZE = '93ca74667982a91ea563b4b01ac25b0f6691913a4b7138f845c19069641e83ae'
STUDY = 'eb0edfc4473ade83eb449a4ffdf460b0ff70fbf32652d2fc7cdf3c175dd35c52'
AUDIT = 'd7af937a8abd1828cb80521eb3d1638b0f8742a80cb25f4861f2892bbf57870c'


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
    queries, budgets, orders, assignments, pooled = [], [], [], [], []
    for f in report['families']:
        for q in f['queries']:
            best, upper = display(q['shared_best']), display(q['worst']['epsilon'])
            queries.append({'family': f['id'], 'L': q['L'], 'independent_best_exact': q['independent_best'],
                'shared_best_exact': q['shared_best'], 'coupling_penalty_exact': q['coupling_penalty'], 'fixed_center_exact': q['fixed_center'],
                'joint_worst_exact': q['worst']['epsilon'], 'best_lo_outward': best[0], 'best_hi_outward': best[1],
                'worst_lo_outward': upper[0], 'worst_hi_outward': upper[1], 'orders': len(q['order_certificates']), 'chosen_order': q['best_order_index']})
            for d in q['budget_decisions']:
                budgets.append({'family': f['id'], 'L': q['L'], 'epsilon': d['epsilon'], 'status': d['status'],
                    'independent_channels_compatible': d['independent_channels_compatible'], 'fixed_centers_compatible': d['fixed_centers_compatible']})
            for index, c in enumerate(q['order_certificates']):
                dual = c['dual']
                orders.append({'family': f['id'], 'L': q['L'], 'order_index': index, 'epsilon_exact': c['epsilon'],
                    'dual_kind': dual['kind'] if dual else 'NONNEGATIVITY', 'span_gap_count': dual['gap_count'] if dual and dual['kind'] == 'SPAN' else 0,
                    'chosen': index == q['best_order_index']})
                for name, x, ct, cp in zip(c['order'], c['coordinates'], c['values']['CT'], c['values']['CP'], strict=True):
                    assignments.append({'family': f['id'], 'L': q['L'], 'role': 'ORDER', 'order_index': index, 'row_id': name,
                        'shared_J_exact': x, 'CT_exact': ct, 'CP_exact': cp, 'epsilon_exact': c['epsilon']})
            w = q['worst']
            for name, x, ct, cp in zip(f['observation_ids'], w['coordinates'], w['values']['CT'], w['values']['CP'], strict=True):
                assignments.append({'family': f['id'], 'L': q['L'], 'role': 'WORST', 'order_index': '', 'row_id': name,
                    'shared_J_exact': x, 'CT_exact': ct, 'CP_exact': cp, 'epsilon_exact': w['epsilon']})
            if f['cohort'] == 'POOLED' and Q(q['L']) == Q(1, 5):
                d = next(d for d in q['budget_decisions'] if Q(d['epsilon']) == Q(1, 200))
                pooled.append({'propeller': f['propeller'], 'shape': f['shape'], 'independent_exact': q['independent_best'],
                    'shared_exact': q['shared_best'], 'center_exact': q['fixed_center'], 'worst_exact': w['epsilon'],
                    'shared_display': best, 'center_display': display(q['fixed_center']), 'worst_display': upper,
                    'penalty_exact': q['coupling_penalty'], 'budget_one_two_hundredth_status': d['status']})
    tables = {'shared-coordinates-queries.csv': queries, 'shared-coordinates-budgets.csv': budgets,
              'shared-coordinates-orders.csv': orders, 'shared-coordinates-assignments.csv': assignments}
    raw = {}
    for name, rows in tables.items():
        out = io.StringIO(newline=''); writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); raw[name] = out.getvalue().encode()
    analysis = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': report['summary'], 'pooled_at_L_one_fifth': pooled, 'all_source_penalties_zero': all(Q(q['coupling_penalty']) == 0 for f in report['families'] for q in f['queries']),
        'authored_positive_penalties': [{'shape': e['shape'], 'independent_exact': e['independent_best'], 'shared_exact': e['order_certificate']['epsilon']} for e in report['authored_counterexamples']],
        'CSV_rows': {n: len(rows) for n, rows in tables.items()}, 'CSV_sha256': {n: hashlib.sha256(data).hexdigest() for n, data in raw.items()},
        'new_downloads': 0, 'new_measurements': 0, 'physical_validation': False, 'model_shared_coordinates_are_not_apparatus_calibration': True,
        'robust_quantifier': 'forall_coordinate_vector_exists_function_pair', 'limits': report['limits']}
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
    target = OUT / 'shared-coordinates-analysis.json'
    if args.check:
        assert target.read_bytes() == record.encoded(analysis)
    else:
        record.write(target, analysis)
    print({'status': 'PASS', 'CSV_rows': analysis['CSV_rows'], 'summary': analysis['summary']})
