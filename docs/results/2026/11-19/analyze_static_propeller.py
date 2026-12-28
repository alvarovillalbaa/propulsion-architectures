"""Exact comparison tables and outward display bounds for all static rows."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent; OWNER = Path(__file__).resolve().parents[4]; STAGE = OWNER/'successors/uiuc-static-v1'
sys.path.insert(0, str(STAGE)); import record
FREEZE = '44998b342d5c54c83ffde66fc7aa56d6a0d3e4c98e3407a1d9ffe39792292d48'
ACQUISITION = 'f66da91f4a7b73a8c3960541e338ddb24bcd241d6862b7683cfb170f7d0b3bb0'
STUDY = '828c3959de68d9f48b078f57b6cd97da5b392f5f364f9fe972e48fc8ca6a2a1d'
AUDIT = 'ac4623c6c5a7a357bceaae860d36e117c403efd0c20ab7e9f9adace4a2d1f855'

def csv_bytes(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()
def shown(value, upper=False):
    q = Q(value)*1000; n = -((-q.numerator)//q.denominator) if upper else q.numerator//q.denominator
    whole, part = divmod(abs(n), 1000); return ('-' if n < 0 else '')+str(whole)+'.'+str(part).zfill(3)
def display(lo, hi=None): return '['+shown(lo)+', '+shown(lo if hi is None else hi, True)+']'

def analyze():
    record.checked(FREEZE)
    for name, pin in [('acquisition.json', ACQUISITION), ('study.json', STUDY), ('audit.json', AUDIT)]: assert record.sha(STAGE/'results'/name) == pin
    report = record.load(STAGE/'results/study.json'); audit = record.load(STAGE/'results/audit.json'); acq = record.load(STAGE/'results/acquisition.json')
    assert report['status'] == audit['status'] == acq['status'] == 'PASS'
    rows = []; metrics = []; curves = []; displays = []; model_displays = []; directions = {'better': 0, 'equal': 0, 'worse': 0}
    for c in report['curves']:
        fm = [min(r['FM_pico'][0] for r in c['rows']), max(r['FM_pico'][1] for r in c['rows'])]
        curves.append({'id': c['id'], 'source_rows': c['source_rows'], 'calibration_rows': c['calibration_rows'], 'evaluation_rows': c['evaluation_rows'],
            'RPM_min_exact': c['rows'][0]['rpm_exact'], 'RPM_max_exact': c['rows'][-1]['rpm_exact'], 'calibration_RPM_ceiling_exact': c['calibration_RPM_ceiling_exact'],
            'FM_min_pico': fm[0], 'FM_max_pico': fm[1], 'raw_sha256': c['raw_sha256'], 'FM_proved_above_one_rows': len(c['FM_proved_greater_than_one_rows']), 'FM_unresolved_at_one_rows': len(c['FM_unresolved_at_one_rows'])})
        displays.append({'id': c['id'], 'source_rows': c['source_rows'], 'calibration_rows': c['calibration_rows'], 'evaluation_rows': c['evaluation_rows'], 'FM_range': display(Q(fm[0], 10**12), Q(fm[1], 10**12))})
        for arm, channels in c['metrics'].items():
            all_pass = all(m['within_5percent_max_relative_diagnostic'] for m in channels.values())
            model_displays.append({'id': c['id'], 'arm': arm, 'CT_max_error_percent': display(100*Q(channels['CT']['maximum_absolute_relative_error_exact'])),
                'CP_max_error_percent': display(100*Q(channels['CP']['maximum_absolute_relative_error_exact'])), 'both_channels_within_5percent': all_pass})
            for key, m in channels.items():
                a, b = c['models_exact'][arm][key]
                metrics.append({'id': c['id'], 'arm': arm, 'coefficient': key, 'intercept_exact': a, 'slope_per_RPM_exact': b,
                    **{k: v for k, v in m.items() if k != 'rms_coefficient_error_pico'}, 'rms_coefficient_error_pico_lo': m['rms_coefficient_error_pico'][0], 'rms_coefficient_error_pico_hi': m['rms_coefficient_error_pico'][1]})
        for row in c['rows']:
            for arm in ('constant', 'linear'):
                rows.append({'id': c['id'], 'arm': arm, **{k: v for k, v in row.items() if k not in ('constant', 'linear', 'FM_pico')},
                    'FM_pico_lo': row['FM_pico'][0], 'FM_pico_hi': row['FM_pico'][1], **row[arm]})
        for key in ('CT', 'CP'):
            before, after = (Q(c['metrics'][a][key]['maximum_absolute_relative_error_exact']) for a in ('constant', 'linear'))
            directions['better' if after < before else 'worse' if after > before else 'equal'] += 1
    tables = {'static-propeller-curves.csv': curves, 'static-propeller-metrics.csv': metrics, 'static-propeller-predictions.csv': rows}
    payloads = {name: csv_bytes(values) for name, values in tables.items()}
    result = {'version': record.VERSION, 'status': 'PASS', 'analyzer_sha256': record.sha(Path(__file__)), 'pins': {'freeze.json': FREEZE, 'results/acquisition.json': ACQUISITION, 'results/study.json': STUDY, 'results/audit.json': AUDIT},
        'counts': audit['counts'], 'raw_bytes': acq['raw_bytes'], 'display_curves': displays, 'display_models': model_displays,
        'diagnostic_channels_passed': {a: sum(m['within_5percent_max_relative_diagnostic'] for c in report['curves'] for m in c['metrics'][a].values()) for a in ('constant', 'linear')},
        'both_channel_curve_passes': {a: sum(r['both_channels_within_5percent'] for r in model_displays if r['arm'] == a) for a in ('constant', 'linear')},
        'linear_vs_constant_max_relative_error_directions': directions, 'CSV': {name: {'rows': len(tables[name]), 'sha256': hashlib.sha256(raw).hexdigest()} for name, raw in payloads.items()},
        'data_GETs': 3, 'automatic_retries': 0, 'new_primary_measurements': 0, 'globally_untouched_holdout': False,
        'physical_uncertainty_enclosed': False, 'material_or_rotor_qualification': False, 'operating_authority': 'none'}
    return result, tables, payloads

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); a = p.parse_args(); result, tables, payloads = analyze()
    if a.check:
        assert (OUT/'static-propeller-analysis.json').read_bytes() == record.encoded(result)
        for name, raw in payloads.items(): assert (OUT/name).read_bytes() == raw
    else:
        record.write(OUT/'static-propeller-analysis.json', result)
        for name, raw in payloads.items():
            with (OUT/name).open('xb') as stream: stream.write(raw)
    print({'status': 'PASS', 'counts': result['counts'], 'models': result['display_models'], 'FM': result['display_curves']})
