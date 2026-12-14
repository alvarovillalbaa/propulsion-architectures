"""Complete sine-onset tables and outward displays without a dynamics solver."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/sine-onset-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'b32f849f595e3ba837bca9f6c6b15e719d2b1f9affb4817ce4cadfc683614226'
STUDY = '8ff7c94d72154a6d7e4cd1cd3aa3f30607a10c9725971ee66f367c887c5411ec'
AUDIT = '663a7b40186b00fbbade762ee8385e2e0017ce3474b432e6c002672a8917d01d'
UNITS = record.load(STAGE/'protocol.json')['unit_roles']


def outward(q):
    s = 10**6
    x = F(q)*s
    def fixed(n):
        return ('-' if n < 0 else '')+f'{abs(n)//s}.{abs(n)%s:06d}'
    return [fixed(x.__floor__()), fixed(x.__ceil__())]


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    d = record.load(STAGE/'results/study.json')
    tables = {'views': d['views'], 'forms': d['forms'], 'trials': [], 'queries': [], 'decisions': d['decisions']}
    for r in d['trials']:
        row = {k: r[k] for k in ['trial_id', 'query_id', 'parent_trial_id', 'parent_static_id', 'curvature_dimension_per_cell',
            'form_sha256', 'coefficients_sha256', 'energy_and_residual_sha256', 'mass_norm_squared_sha256']}
        for key in ['mass_norm_interval', 'onset_component_interval', 'intersection_through_level']:
            row.update({key+'_lower': r[key][0], key+'_upper': r[key][1]})
        tables['trials'].append(row)
    for r in d['queries']:
        row = {k: r[k] for k in ['query_id', 'view', 'case', 'rpm', 'source_domain_status', 'forcing_order', 'forcing_squared_s_minus2', 'status']}
        for key in ['accepted_particular_interval', 'rms_interval', 'onset_component_interval', 'uniform_worst_RMS_reference']:
            row.update({key+'_lower': '' if r[key] is None else r[key][0], key+'_upper': '' if r[key] is None else r[key][1]})
        row['all_time_error_over_static_amplitude_upper'] = r['all_time_error_over_static_amplitude_upper']
        row['RMS_display_lower'] = '' if r['rms_interval'] is None else outward(r['rms_interval'][0])[0]
        row['RMS_display_upper'] = '' if r['rms_interval'] is None else outward(r['rms_interval'][1])[1]
        tables['queries'].append(row)
    raw = {}
    for name, rows in tables.items():
        f = io.StringIO(newline='')
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['sine-onset-'+name+'.csv'] = f.getvalue().encode()
    by_q = {r['query_id']: r for r in d['queries']}
    order_counts = {}
    for order in p['forcing_orders'][1:]:
        selected = [r for r in d['decisions'] if by_q[r['query_id']]['forcing_order'] == order and F(by_q[r['query_id']]['forcing_squared_s_minus2']) > 0]
        order_counts[order] = {cap: dict(Counter(r['status'] for r in selected if r['budget'] == cap)) for cap in p['relative_RMS_budgets']}
    rows = [r for r in d['queries'] if r['case'] == 'uniform' and r['rpm'] == 1500 and r['forcing_order'] == '1']
    assert len(rows) == 1
    r = rows[0]
    graph = {'version': 'ae03/sine-onset/lineage/1.0.0', 'study_sha256': STUDY, 'unit_roles': p['unit_roles'],
        'accepted_parent_reports': record.PINS, 'reconstructed_parent_trial_ids': [t['parent_trial_id'] for t in d['trials']],
        'new_mass_norm_hashes': [t['mass_norm_squared_sha256'] for t in d['trials']],
        'scope': '126new mass certificates regenerate accepted positive-frequency states;old static/particular proofs reused,not globally re-audited'}
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT, 'counts': d['counts'],
        'positive_spin_order_budget_counts': order_counts,
        'uniform_1500rpm_one_rev_RMS_display': [outward(r['rms_interval'][0])[0], outward(r['rms_interval'][1])[1]],
        'uniform_1500rpm_accepted_particular_display': [outward(r['accepted_particular_interval'][0])[0], outward(r['accepted_particular_interval'][1])[1]],
        'physical_validation': False, 'RMS_is_not_finite_time_or_stress': True,
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'sine-onset-'+n+'.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v)*len(v[0]) for v in tables.values()),
        'lineage_sha256': record.hashlib.sha256(record.encoded(graph)).hexdigest()}
    return summary, tables, raw, graph


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw, graph = analyze()
    for name, obj in [('sine-onset-analysis.json', summary), ('sine-onset-lineage.json', graph)]:
        if a.check:
            assert (OUT/name).read_bytes() == record.encoded(obj)
        else:
            record.write(OUT/name, obj)
    for name, data in raw.items():
        if a.check:
            assert (OUT/name).read_bytes() == data
        else:
            with (OUT/name).open('xb') as f:
                f.write(data)
    print({'status': 'PASS', 'counts': summary['counts'], 'CSV_rows': summary['CSV_rows'], 'CSV_cells': summary['CSV_cells']})
