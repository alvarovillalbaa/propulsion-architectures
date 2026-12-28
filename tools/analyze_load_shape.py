"""Exact displays and full CSV readback for the frozen beam operator study."""
import argparse
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/load-shape-bounds-v1'
OUT = OWNER/'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'a0dc95de17fa547ed58e394e0920425b3b276d8aad35ade0a1fd7c730dc718ee'


def outward_mm(text):
    value = Q(text)*1000*10**6
    low = value.numerator//value.denominator
    high = -((-value.numerator)//value.denominator)
    def show(n):
        sign = '-' if n < 0 else ''
        n = abs(n)
        return sign+str(n//10**6)+'.'+str(n%10**6).zfill(6)
    return [show(low), show(high)]


def encoded_csv(rows):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()


def analyze():
    record.checked(FREEZE)
    report, audit = (record.load(STAGE/'results'/n) for n in ['study.json', 'audit.json'])
    if audit['status'] != 'PASS' or audit['study_sha256'] != record.sha(STAGE/'results/study.json'):
        raise ValueError('unaccepted audit')
    sources = {r['case']: r for r in report['sources']}
    slots = []
    for r in report['slots']:
        source = sources[r['case']]
        slots.append({'case': r['case'], 'cap_ratio': r['cap_ratio'], 'status': r['status'],
            'inherited_domain_status': r['inherited_domain_status'], 'source_load_within_cap': r.get('source_load_within_cap', ''),
            'aerodynamic_force_N_exact': source['aerodynamic_force_N'], 'aerodynamic_root_moment_N_m_exact': source['aerodynamic_root_moment_N_m'],
            'centroid_m_exact': r.get('centroid_m', ''), 'cap_N_m_exact': r.get('cap_N_m', ''),
            'aerodynamic_lower_m_exact': r.get('lower_m', ''), 'aerodynamic_upper_m_exact': r.get('upper_m', ''),
            'body_displacement_m_exact': source['body_tip_deflection_m'],
            'total_lower_m_exact': r.get('total_lower_m', ''), 'total_upper_m_exact': r.get('total_upper_m', '')})
    source_rows, ranges = [], []
    for r in report['sources']:
        case = r['case']
        limit = next(s for s in report['slots'] if s['case'] == case and s['cap_ratio'] == 'unbounded')
        ratio = Q(limit['upper_m'])/Q(limit['lower_m']) if Q(limit['lower_m']) else None
        ranges.append({'case': case, 'total_lower_mm_outward': outward_mm(limit['total_lower_m']),
            'total_upper_mm_outward': outward_mm(limit['total_upper_m']),
            'aerodynamic_upper_over_lower_exact': None if ratio is None else str(ratio),
            'inherited_domain_status': r['inherited_domain_status'], 'limit_status': limit['status']})
        source_rows.append({'case': case, 'inherited_domain_status': r['inherited_domain_status'],
            'source_aerodynamic_force_N_exact': r['aerodynamic_force_N'], 'source_aerodynamic_root_moment_N_m_exact': r['aerodynamic_root_moment_N_m'],
            'source_total_tip_deflection_m_exact': r['source_total_tip_deflection_m'],
            'parent_tip_deflection_m_printed_exact': r['inherited_tip_deflection_m'],
            'decimal_reinterpretation_difference_m_exact': r['parent_decimal_reinterpretation_difference_m']})
    tables = {'load-shape-slots.csv': slots, 'load-shape-sources.csv': source_rows}
    payloads = {name: encoded_csv(rows) for name, rows in tables.items()}
    analysis = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': record.sha(STAGE/'results/study.json'),
        'audit_sha256': record.sha(STAGE/'results/audit.json'), 'counts': report['counts'], 'uncapped_ranges': ranges,
        'CSV_rows': {n: len(r) for n, r in tables.items()}, 'new_measurements': 0,
        'bounds_scope': 'written_unprestressed_operator_only', 'physical_deflection_bounds': False}
    return analysis, tables, payloads


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    result, tables, payloads = analyze()
    outputs = {OUT/'load-shape-analysis.json': record.encoded(result), **{OUT/n: b for n, b in payloads.items()}}
    for path, raw in outputs.items():
        if args.check:
            if path.read_bytes() != raw:
                raise ValueError('presentation differs:' + path.name)
        else:
            with path.open('xb') as stream:
                stream.write(raw)
    cells = rows = 0
    for name, wanted in tables.items():
        actual = list(csv.DictReader(io.StringIO((OUT/name).read_text(), newline='')))
        if len(actual) != len(wanted):
            raise ValueError('CSV row closure differs')
        for a, b in zip(actual, wanted, strict=True):
            if a != {k: str(v) for k, v in b.items()}:
                raise ValueError('CSV cell differs')
            cells += len(a)
            rows += 1
    print({'status': 'PASS', 'CSV_rows': rows, 'CSV_cells': cells})


if __name__ == '__main__':
    main()
