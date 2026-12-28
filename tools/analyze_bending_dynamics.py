"""Complete deterministic dynamic tables and outward frequency display."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/bending-dynamics-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import audit
import inputs
import record
FREEZE = 'c4a38b0332b72183fda7373af45795c20bb4cac55e1ac50aa8ed1fb47832cb63'
STUDY = '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc'
AUDIT = 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca'


def accepted():
    p = record.checked(FREEZE)
    if record.sha(STAGE / 'results/study.json') != STUDY or record.sha(STAGE / 'results/audit.json') != AUDIT:
        raise ValueError('accepted study/audit identity differs')
    report, independent = record.load(STAGE / 'results/study.json'), record.load(STAGE / 'results/audit.json')
    if audit.verify(report, FREEZE, STUDY) != independent:
        raise ValueError('accepted independent audit differs')
    return p, report, independent


def source_graph(report, p):
    errors = []
    try:
        if report['parent_report_sha256'] != record.PINS or report['unit_roles'] != p['unit_roles']:
            raise ValueError('parent identities or units differ')
        cards, roles = inputs.sources()
        if [c['card'] for c in report['cards']] != cards:
            raise ValueError('source card mapping differs')
        by_key = {(o['card_id'], o['rpm']): o for o in report['operators']}
        if len(by_key) != len(report['operators']) or len(by_key) != 17:
            raise ValueError('operator coverage differs')
        views = []
        for role in roles:
            for rpm in role['rpm_values']:
                operator = by_key.get((role['card_id'], rpm))
                if operator is None:
                    raise ValueError('source operator unavailable')
                views.append({'case': role['case'], 'rpm': rpm, 'card_id': role['card_id'], 'operator_id': operator['operator_id'], 'inherited_domain_status': role['inherited_domain_status']})
        if report['views'] != views:
            raise ValueError('complete source/domain graph differs')
    except ValueError as exc:
        errors.append({'code': 'bending_dynamics_source_graph_refused', 'reason': str(exc)})
    return errors


def outward(value, up=False):
    x = F(value) * 10 ** 6
    n = x.numerator // x.denominator
    if up and x.denominator != 1:
        n += 1
    sign = '-' if n < 0 else ''
    n = abs(n)
    return sign + str(n // 10 ** 6) + '.' + str(n % 10 ** 6).zfill(6)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p, r, _ = accepted()
    if source_graph(r, p):
        raise ValueError('source graph differs')
    operators, trials, views, decisions, comparisons, matrices, sections = [], [], [], [], [], [], []
    for c in r['cards']:
        for i, s in enumerate(c['card']['sections']):
            sections.append({'card_id': c['card']['card_id'], 'section': i, 'root_radius_m': c['card']['root_radius_m'], 'evidence': c['card']['evidence'], 'compliance_trace_s2': c['compliance_trace_s2'], **s})
        for kind in ['bending_matrix', 'centrifugal_matrix', 'mass_matrix']:
            for i, row in enumerate(c[kind]):
                for j, value in enumerate(row):
                    matrices.append({'card_id': c['card']['card_id'], 'matrix': kind, 'basis_i_power': i + 2, 'basis_j_power': j + 2, 'value_exact': value})
    for o in r['operators']:
        low, high = o['continuum_squared_frequency_interval_s_minus2']
        fl, fu = o['frequency_Hz_interval']
        operators.append({'operator_id': o['operator_id'], 'card_id': o['card_id'], 'rpm': o['rpm'], 'Omega_squared_s_minus2': o['Omega_squared_s_minus2'],
            'continuum_lambda_lower': low, 'continuum_lambda_upper': high, 'frequency_lower_exact': fl, 'frequency_upper_exact': fu,
            'frequency_lower_down_6dp_Hz': outward(fl), 'frequency_upper_up_6dp_Hz': outward(fu), 'one_per_rev_below_first_mode': o['one_per_rev_below_first_mode']})
        for t in o['ritz_trials']:
            trials.append({'operator_id': o['operator_id'], 'card_id': o['card_id'], 'rpm': o['rpm'], 'dimension': t['dimension'],
                'finite_Ritz_lambda_lower': t['ritz_squared_frequency_bracket_s_minus2'][0], 'finite_Ritz_lambda_upper': t['ritz_squared_frequency_bracket_s_minus2'][1], 'finite_lower_is_continuum_lower': False})
    for v in r['views']:
        o = r['operators'][v['operator_id']]
        views.append({**v, 'frequency_lower_down_6dp_Hz': outward(o['frequency_Hz_interval'][0]), 'frequency_upper_up_6dp_Hz': outward(o['frequency_Hz_interval'][1], True)})
    for d in r['decisions']:
        box = d['error_norm_interval']
        decisions.append({k: d[k] for k in ['case', 'rpm', 'operator_id', 'forcing_order', 'forcing_squared_s_minus2', 'budget', 'status']} |
            {'uniform_energy_error_lower': None if box is None else box[0], 'uniform_energy_error_upper': None if box is None else box[1]})
    for c in r['source_comparisons']:
        comparisons.append({k: c[k] for k in ['rpm', 'method', 'mode', 'source_printed_Hz', 'printing_box_status']} |
            {'printing_box_lower_Hz': c['source_printing_box_Hz'][0], 'printing_box_upper_Hz': c['source_printing_box_Hz'][1],
                'model_lower_down_6dp_Hz': outward(c['new_continuum_frequency_Hz_interval'][0]), 'model_upper_up_6dp_Hz': outward(c['new_continuum_frequency_Hz_interval'][1], True)})
    tables = {'bending-dynamics-' + name + '.csv': rows for name, rows in [('operators', operators), ('ritz', trials), ('views', views), ('decisions', decisions), ('source-comparisons', comparisons), ('matrices', matrices), ('sections', sections)]}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    analysis = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'summary': r['counts'], 'CSV': {name: {'sha256': hashlib.sha256(payloads[name]).hexdigest(), 'bytes': len(payloads[name]), 'rows': len(rows), 'cells': sum(len(x) for x in rows)} for name, rows in tables.items()},
        'CSV_rows': sum(len(rows) for rows in tables.values()), 'CSV_cells': sum(len(row) for rows in tables.values() for row in rows),
        'unresolved_decisions': [d for d in r['decisions'] if 'UNRESOLVED' in d['status']], 'outward_operator_intervals': operators,
        'physical_validation': False, 'new_measurements': 0, 'actual_inherited_load_error_estimated': False, 'operating_authority': 'none', 'limits': p['limits']}
    return analysis, tables, payloads


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, _, payloads = analyze()
    for name, raw in payloads.items():
        path = OUT / name
        if args.check:
            if path.read_bytes() != raw:
                raise ValueError('CSV differs:' + name)
        else:
            with path.open('xb') as stream:
                stream.write(raw)
    path = OUT / 'bending-dynamics-analysis.json'
    if args.check:
        if path.read_bytes() != record.encoded(result):
            raise ValueError('analysis differs')
    else:
        record.exclusive(path, result)
    print({'status': 'PASS', 'CSV_rows': result['CSV_rows'], 'CSV_cells': result['CSV_cells']})


if __name__ == '__main__':
    main()
