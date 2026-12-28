"""Deterministic exact CSVs and outward summaries of the frozen source study."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; STAGE = OWNER/'successors/advancing-propeller-v1'; OUT = OWNER/'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); import record
FREEZE = 'eb20af7873f14b29d1e8d7e6acf9a18a6452c4420115fb8cc8fb28535b988c50'
ACQUISITION = '28032b684ce649dca3841d0f530d1e1ba4a9d6bc509c4cc2c0e043c6cda57f6f'
STUDY = 'a79e651f54cd7c1311162478a8e073cb2f9afc9a1cf70b5bc8b3b3e86f306e01'
AUDIT = 'bb4567e289502b5b50439f4af9ac98d81d15b77e3e5ae7ee0371a0f7025a007d'


def display(q, upper=False, places=8):
    q = Q(q); scale = 10**places
    n = -((-q.numerator*scale)//q.denominator) if upper else q.numerator*scale//q.denominator
    sign = '-' if n < 0 else ''; n = abs(n)
    return sign+str(n//scale)+'.'+str(n%scale).zfill(places)


def csv_bytes(rows):
    f = io.StringIO(newline=''); w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return f.getvalue().encode()


def analyze():
    record.checked(FREEZE); record.acquisition(ACQUISITION, FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s = record.load(STAGE/'results/study.json'); a = record.load(STAGE/'results/audit.json'); assert a['study_sha256'] == STUDY
    curves = []; points = []; cells = []
    for c in s['curves']:
        if c['status'] != 'PROCESSED':
            raise ValueError('presentation requires explicit source-refusal adaptation')
        peak = c['interpolant_peak']; js = sorted(set(tuple(v['J']) for v in peak['candidates']), key=lambda pair: Q(pair[0]))
        kind = 'OBSERVED_SUPPORT_BOUNDARY' if peak['at_observed_support_boundary'] else 'INTERIOR_OF_CELL' if any(v['kind'] == 'INTERIOR_MAXIMUM' for v in peak['candidates']) else 'SOURCE_KNOT'
        curves.append({'id': c['id'], 'RPM_label': c['RPM_label'], 'rows': len(c['rows']), 'J_min_exact': c['J_support'][0], 'J_max_exact': c['J_support'][1],
            'maximum_kind': kind, 'peak_J_lower_exact': js[0][0], 'peak_J_upper_exact': js[-1][1],
            'peak_J_lower_out8': display(js[0][0]), 'peak_J_upper_out8': display(js[-1][1], True),
            'peak_eta_lower_exact': peak['eta'][0], 'peak_eta_upper_exact': peak['eta'][1],
            'peak_eta_lower_out8': display(peak['eta'][0]), 'peak_eta_upper_out8': display(peak['eta'][1], True),
            'sampled_max_eta_exact': peak['sampled_max_eta'], 'gain_over_samples_lower_exact': peak['gain_over_sampled_max'][0], 'gain_over_samples_upper_exact': peak['gain_over_sampled_max'][1]})
        for p in c['rows']:
            flat = {'id': c['id'], 'source_line': p['line'], 'J_lexeme': p['lexemes'][0], 'CT_lexeme': p['lexemes'][1], 'CP_lexeme': p['lexemes'][2], 'eta_published_lexeme': p['lexemes'][3],
                'eta_recomputed_exact': p['eta_from_printed_coefficients'], 'eta_minus_published_exact': p['eta_minus_published'], 'rounding_compatible': p['rounding_compatible'], 'regime': p['regime'], 'ideal_gap_status': p['ideal_gap_status']}
            for field in ['rounding_eta_box', 'ideal_CP', 'CP_minus_ideal']:
                vals = p[field]; flat[field+'_lower_exact'] = '' if vals is None else vals[0]; flat[field+'_upper_exact'] = '' if vals is None else vals[1]
            points.append(flat)
        for i, cell in enumerate(c['cells']):
            flat = {'id': c['id'], 'cell': i, 'left_source_line': cell['source_lines'][0], 'right_source_line': cell['source_lines'][1], 'status': cell['status'],
                'source_J_left_exact': cell['source_J'][0], 'source_J_right_exact': cell['source_J'][1],
                'domain_J_left_exact': '' if cell['domain'] is None else cell['domain'][0], 'domain_J_right_exact': '' if cell['domain'] is None else cell['domain'][1],
                'interior_maximum_count': sum(v['kind'] == 'INTERIOR_MAXIMUM' for v in cell['candidates'])}
            for key, v in zip(['CT_slope', 'CT_intercept', 'CP_slope', 'CP_intercept'], cell['coefficients'], strict=True): flat[key+'_exact'] = v
            cells.append(flat)
    tables = {'advancing-propeller-curves.csv': curves, 'advancing-propeller-points.csv': points, 'advancing-propeller-cells.csv': cells}
    payloads = {n: csv_bytes(rows) for n, rows in tables.items()}
    result = {'version': record.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'acquisition': ACQUISITION, 'study': STUDY, 'audit': AUDIT}, 'counts': s['counts'],
        'curve_display': curves, 'global_maxima_by_location': {kind: sum(c['maximum_kind'] == kind for c in curves) for kind in ['INTERIOR_OF_CELL', 'SOURCE_KNOT', 'OBSERVED_SUPPORT_BOUNDARY']},
        'minimum_ideal_power_gap_lower_exact': str(min(Q(p['CP_minus_ideal_lower_exact']) for p in points if p['regime'] == 'PROPULSIVE')),
        'maximum_absolute_published_eta_residual_exact': str(max(abs(Q(p['eta_minus_published_exact'])) for p in points)),
        'CSV': {n: {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b), 'rows': len(tables[n])} for n, b in payloads.items()},
        'new_measurements': 0, 'physical_uncertainty_bounds': False, 'specimen_identity_authenticated': False, 'new_holdout_claimed': False,
        'scope': 'Published source-point arithmetic and declared coefficient interpolants only; no physical optimum, error attribution, material or installed-system inference.'}
    return result, tables, payloads


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); a = p.parse_args(); result, tables, payloads = analyze()
    payloads['advancing-propeller-analysis.json'] = record.encoded(result)
    for n, raw in payloads.items():
        if a.check: assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as f: f.write(raw)
    print({'status': 'PASS', 'tables': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows), 'global_maxima': result['global_maxima_by_location']})
