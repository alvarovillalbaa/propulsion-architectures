"""Exact geometry tables and outward displays; no source requests or new fits."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent; OWNER = OUT.parents[3]; STAGE = OWNER/'successors/geometry-source-v1.0.1'
sys.path.insert(0, str(STAGE)); import common
record = common.record
FREEZE = 'bfb46578f28491376e84174ac1b76df9408f3a0237cf64e17f9815dcc23a4857'
ACQUISITION = '9b517417beac19c2e3ec150efce281fe302c0dcc55c17a7107e1e3a3e8f6cc68'
STUDY = 'dad1da3169523da1a21e8ec7400d975f756e1d98d1a8bffd6ad3e09b89cc9b94'
AUDIT = '75fce8a13cfe5d3f8a4e301e3922ac70065473143aeec6518c695a9c80bf2a9b'


def display(q, upper=False, places=6):
    scale = 10**places
    n = -((-q.numerator*scale)//q.denominator) if upper else q.numerator*scale//q.denominator
    sign = '-' if n < 0 else ''; n = abs(n)
    return sign+str(n//scale)+'.'+str(n%scale).zfill(places)


def csv_bytes(rows):
    f = io.StringIO(newline=''); w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return f.getvalue().encode()


def analyze():
    common.checked(FREEZE, ACQUISITION)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s = record.load(STAGE/'results/study.json'); a = record.load(STAGE/'results/audit.json')
    assert a['study_sha256'] == STUDY and s['status'] == a['status'] == 'PASS'
    sources = []; knots = []; cells = []; summaries = []
    for source in s['sources']:
        assert source['status'] == 'ADMITTED'
        for r in source['geometry']['rows']:
            sources.append({'source_id': source['id'], 'pair': source['pair'], 'record_id': r['record_id'], 'line': r['line'],
                'r_over_R_exact': str(r['x']), 'c_over_R_exact': str(r['y']),
                'all_source_numbers_exact': json.dumps({k: str(v) for k, v in r['source_values'].items()}, sort_keys=True, separators=(',', ':'))})
    for pair in s['pairs']:
        assert pair['status'] == 'COMPARED'
        name = pair['pair']
        for r in pair['points']:
            knots.append({'pair': name, 'x_exact': str(r['x']), 'uiuc_c_R_exact': str(r['uiuc_y']), 'apc_c_R_exact': str(r['apc_y']), 'difference_exact': str(r['difference'])})
        for r in pair['cells']:
            row = {'pair': name, 'a_exact': str(r['a']), 'b_exact': str(r['b']), 'difference_intercept_exact': str(r['difference_affine'][0]),
                'difference_slope_exact': str(r['difference_affine'][1]), 'interior_zero_exact': '' if r['interior_zero'] is None else str(r['interior_zero']),
                'signed_integral_exact': str(r['signed_integral']), 'absolute_integral_exact': str(r['absolute_integral']), 'square_integral_exact': str(r['square_integral'])}
            for key in ['uiuc', 'apc']:
                for k, value in enumerate(r['moments'][key]): row[key+'_moment_'+str(k)+'_exact'] = str(value)
            cells.append(row)
        row = {'pair': name, 'domain_lower_exact': str(pair['common_domain'][0]), 'domain_upper_exact': str(pair['common_domain'][1]),
            'maximum_chord_difference_exact': str(pair['maximum_absolute_difference']), 'maximizers_x_exact': ';'.join(map(str, pair['maximizers_x'])),
            'minimum_equal_allowance_exact': str(pair['minimum_equal_per_source_allowance']),
            'relative_signed_percent_exact': str(100*pair['relative_signed_chord_integral']),
            'relative_signed_percent_lower_out6': display(100*pair['relative_signed_chord_integral']),
            'relative_signed_percent_upper_out6': display(100*pair['relative_signed_chord_integral'], upper=True),
            'relative_L1_percent_exact': str(100*pair['relative_L1_chord_integral']),
            'relative_L1_percent_lower_out6': display(100*pair['relative_L1_chord_integral']),
            'relative_L1_percent_upper_out6': display(100*pair['relative_L1_chord_integral'], upper=True),
            'mean_square_difference_exact': str(pair['mean_square_difference']),
            'interior_crossings': sum(c['interior_zero'] is not None for c in pair['cells']), 'physical_correspondence': pair['physical_specimen_correspondence']}
        for key in ['uiuc', 'apc']:
            for k, value in enumerate(pair['moments'][key]): row[key+'_moment_'+str(k)+'_exact'] = str(value)
        summaries.append(row)
    tables = {'geometry-source-sources.csv': sources, 'geometry-source-knots.csv': knots, 'geometry-source-cells.csv': cells, 'geometry-source-summary.csv': summaries}
    payloads = {n: csv_bytes(rows) for n, rows in tables.items()}
    result = {'version': common.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'acquisition': ACQUISITION, 'study': STUDY, 'audit': AUDIT},
        'counts': s['counts'], 'summary_rows': summaries, 'source_numeric_fields_checked': a['source_numeric_fields_checked'],
        'independent_Boole_integrals': a['exact_Boole_moment_integrals']+a['exact_Boole_discrepancy_integrals'],
        'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n])} for n, raw in payloads.items()},
        'all_maxima_at_outer_common_endpoint': all(p['maximizers_x'] == [p['common_domain'][1]] for p in s['pairs']),
        'source_exposed_descriptive_analysis': True, 'physical_validation': False,
        'interpretation': 'Exact piecewise-linear serialized chord differences, not measured uncertainties, design-revision attribution, aerodynamic prediction or specimen authentication.'}
    return result, tables, payloads


def main():
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); a = p.parse_args(); result, tables, payloads = analyze()
    payloads['geometry-source-analysis.json'] = record.encoded(result)
    for n, raw in payloads.items():
        if a.check: assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as f: f.write(raw)
    print({'status': 'PASS', 'tables': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(row) for rows in tables.values() for row in rows)})


if __name__ == '__main__': main()
