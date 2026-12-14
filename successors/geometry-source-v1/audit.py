"""Independent Decimal parsing, barycentric joins and exact Boole quadrature.

Only strict record/admission helpers are shared. No primary parser/model import.
"""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
import re
import record


def need(x, why):
    if not x: raise ValueError(why)


def parse(raw, spec):
    lines = raw.decode('ascii').splitlines(); entries = []
    def decimal_tokens(line):
        fields = line.split()
        need(all(re.fullmatch(r'[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', t) for t in fields), 'audit numeric grammar')
        ds = list(map(Decimal, fields)); need(all(d.is_finite() for d in ds), 'audit finite decimals')
        return [Q(*d.as_integer_ratio()) for d in ds]
    if spec['kind'] == 'uiuc':
        need(lines[0].split() == ['r/R', 'c/R', 'beta'], 'audit UIUC header')
        for index in range(1, len(lines)):
            if not lines[index].strip(): continue
            v = decimal_tokens(lines[index]); need(len(v) == 3, 'audit UIUC width')
            entries.append({'record_id': spec['id']+':line:'+str(index+1), 'line': index+1, 'x': v[0], 'y': v[1],
                            'source_values': {'r_over_R': v[0], 'c_over_R': v[1], 'beta': v[2]}})
        metadata = {'kind': 'uiuc', 'radius_in': None, 'blade_count': None, 'beta_datum': 'not established by this table'}
    else:
        need(lines[0].split()[0] == spec['label'], 'audit APC label')
        radius_lines = [line for line in lines if line.strip().startswith('RADIUS:')]
        blade_lines = [line for line in lines if line.strip().startswith('BLADES:')]
        need(len(radius_lines) == len(blade_lines) == 1, 'audit radius/blade count')
        need(radius_lines[0].split()[2:] == ['PROPELLER', 'RADIUS', '(IN)'] and blade_lines[0].split()[2:] == ['NUMBER', 'OF', 'BLADES'], 'audit footer units')
        R = Q(*Decimal(radius_lines[0].split()[1]).as_integer_ratio()); blades = int(blade_lines[0].split()[1])
        need(R > 0 and blades > 0, 'audit positive radius/blades')
        starts = [i for i, line in enumerate(lines) if line.strip().startswith('STATION') and 'CHORD' in line and 'TWIST' in line]
        need(len(starts) == 1, 'audit APC table start'); start = starts[0]+2
        need('(DEG)' in lines[start-1] and '(IN**2)' in lines[start-1], 'audit APC table units')
        names = ('station_in', 'chord_in', 'pitch_quoted', 'pitch_le_te', 'pitch_prather', 'sweep_in', 'rake_in', 'thickness_ratio',
                 'twist_deg', 'max_thickness_in', 'cross_section_in2', 'zhigh_in', 'cgy_in', 'cgz_in')
        for index in range(start, len(lines)):
            if not lines[index].strip(): break
            v = decimal_tokens(lines[index]); need(len(v) == len(names), 'audit APC row width')
            entries.append({'record_id': spec['id']+':line:'+str(index+1), 'line': index+1, 'x': v[0]/R, 'y': v[1]/R,
                            'source_values': dict(zip(names, v, strict=True))})
        metadata = {'kind': 'apc', 'radius_in': R, 'blade_count': blades, 'version_line': lines[1].strip(),
                    'simulation_date_line': lines[2].strip(), 'twist_datum': 'mold LE/TE parting lines; not equated to UIUC beta'}
    need(len(entries) >= 3 and all(0 <= r['x'] <= 1 and r['y'] > 0 for r in entries), 'audit geometry domain')
    need(all(a['x'] < b['x'] for a, b in zip(entries, entries[1:])), 'audit ordered stations')
    return {'id': spec['id'], 'pair': spec['pair'], 'metadata': metadata, 'rows': entries}


def value(rows, x):
    need(rows[0]['x'] <= x <= rows[-1]['x'], 'audit no extrapolation')
    intervals = [(a, b) for a, b in zip(rows, rows[1:]) if a['x'] <= x <= b['x']]
    need(intervals, 'audit interpolation support'); a, b = intervals[0]
    return ((b['x']-x)*a['y']+(x-a['x'])*b['y'])/(b['x']-a['x'])


def boole(f, a, b):
    return (b-a)*sum((w*f(a+(b-a)*Q(i, 4)) for i, w in enumerate([7, 32, 12, 32, 7])), Q(0))/90


def compare(u, v, name):
    first, last = max(u[0]['x'], v[0]['x']), min(u[-1]['x'], v[-1]['x']); need(first < last, 'audit overlapping domain')
    xs = sorted({first, last}|{p['x'] for p in u+v if first <= p['x'] <= last})
    points = []
    for x in xs:
        a, b = value(u, x), value(v, x)
        points.append({'x': x, 'uiuc_y': a, 'apc_y': b, 'difference': b-a})
    cells = []; moments = {'uiuc': [Q(0)]*4, 'apc': [Q(0)]*4}; signed = absolute = squared = Q(0)
    for left, right in zip(points, points[1:]):
        a, b = left['x'], right['x']
        def fu(x): return ((b-x)*left['uiuc_y']+(x-a)*right['uiuc_y'])/(b-a)
        def fv(x): return ((b-x)*left['apc_y']+(x-a)*right['apc_y'])/(b-a)
        def diff(x): return fv(x)-fu(x)
        slopes = [(right[key]-left[key])/(b-a) for key in ['uiuc_y', 'apc_y']]
        coeffs = [[left[key]-m*a, m] for key, m in zip(['uiuc_y', 'apc_y'], slopes, strict=True)]
        d0, d1 = left['difference'], right['difference']; zero = a+(b-a)*(-d0)/(d1-d0) if d0*d1 < 0 else None
        ds = [coeffs[1][0]-coeffs[0][0], coeffs[1][1]-coeffs[0][1]]
        si = boole(diff, a, b)
        ab = abs(si) if zero is None else abs(boole(diff, a, zero))+abs(boole(diff, zero, b))
        sq = boole(lambda x: diff(x)**2, a, b)
        m = {key: [boole(lambda x: f(x)*x**k, a, b) for k in range(4)] for key, f in [('uiuc', fu), ('apc', fv)]}
        for key in m:
            for k, val in enumerate(m[key]): moments[key][k] += val
        signed += si; absolute += ab; squared += sq
        cells.append({'a': a, 'b': b, 'uiuc_affine': coeffs[0], 'apc_affine': coeffs[1], 'difference_affine': ds,
                      'interior_zero': zero, 'signed_integral': si, 'absolute_integral': ab, 'square_integral': sq, 'moments': m})
    top = max(abs(point['difference']) for point in points)
    return {'pair': name, 'status': 'COMPARED', 'common_domain': [first, last], 'points': points, 'cells': cells,
        'moments': moments, 'signed_integral': signed, 'absolute_integral': absolute, 'mean_square_difference': squared/(last-first),
        'relative_signed_chord_integral': signed/moments['uiuc'][0], 'relative_L1_chord_integral': absolute/moments['uiuc'][0],
        'maximum_absolute_difference': top, 'maximizers_x': [p['x'] for p in points if abs(p['difference']) == top],
        'minimum_combined_uniform_allowance': top, 'minimum_equal_per_source_allowance': top/2,
        'serialized_profiles_identical': top == 0, 'physical_specimen_correspondence': 'UNVERIFIED',
        'true_geometry_uncertainty': 'NOT_ESTABLISHED', 'physical_angle_comparison': 'NOT_ADMITTED_datum_unverified'}


def validate(study, freeze, acquisition):
    record.checked(freeze, acquisition)
    specs = record.load(record.HERE/'requests.json')['sources']; acq = record.load(record.HERE/'results/acquisition.json')
    sources = []; raw_numbers = 0
    need(len(study['sources']) == len(specs), 'complete source slots')
    for spec, row, actual in zip(specs, acq['rows'], study['sources'], strict=True):
        item = {'id': spec['id'], 'pair': spec['pair'], 'raw_sha256': row['body']['sha256']}
        if row['status'] != 'ACQUIRED':
            expected = dict(item, status='SOURCE_UNAVAILABLE', geometry=None, refusal='terminal source admission failure')
        else:
            try:
                geometry = parse((record.HERE/row['body']['path']).read_bytes(), spec)
            except ValueError:
                need(actual['status'] == 'GRAMMAR_REFUSED' and actual['geometry'] is None and isinstance(actual['refusal'], str) and actual['refusal'], 'independent grammar refusal')
                expected = dict(item, status='GRAMMAR_REFUSED', geometry=None, refusal=actual['refusal'])
            else:
                expected = dict(item, status='ADMITTED', geometry=geometry, refusal=None)
                raw_numbers += sum(len(r['source_values']) for r in geometry['rows'])
        need(actual == expected, 'independent source rows/normalization'); sources.append(expected)
    pairs = []
    for name in dict.fromkeys(s['pair'] for s in specs):
        selected = [s for s in sources if s['pair'] == name]
        if any(s['status'] != 'ADMITTED' for s in selected):
            pairs.append({'pair': name, 'status': 'UNAVAILABLE_SOURCE', 'source_ids': [s['id'] for s in selected]})
        else:
            pairs.append(compare(selected[0]['geometry']['rows'], selected[1]['geometry']['rows'], name))
    counts = {'sources': len(sources), 'source_statuses': dict(Counter(s['status'] for s in sources)),
        'source_rows': sum(len(s['geometry']['rows']) for s in sources if s['geometry'] is not None), 'pairs': len(pairs),
        'pair_statuses': dict(Counter(p['status'] for p in pairs)), 'comparison_knots': sum(len(p['points']) for p in pairs if p['status'] == 'COMPARED'),
        'comparison_cells': sum(len(p['cells']) for p in pairs if p['status'] == 'COMPARED')}
    expected = {'version': record.VERSION, 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'source_binding_sha256': record.sha(record.HERE/'source-binding.json'), 'status': 'PASS', 'sources': sources, 'pairs': pairs, 'counts': counts,
        'source_exposed_descriptive_analysis': True, 'new_primary_measurements': 0, 'metrology_or_specimen_correspondence_verified': False,
        'physical_validation': False, 'aerodynamic_or_structural_prediction': False, 'old_static_coefficients_or_mechanics_changed': False, 'operating_authority': 'none'}
    need(study == expected, 'complete independent Boole comparison')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'counts': counts, 'source_numeric_fields_checked': raw_numbers, 'exact_Boole_moment_integrals': 8*counts['comparison_cells'],
        'exact_Boole_discrepancy_integrals': 3*counts['comparison_cells'], 'primary_parser_or_model_imported': False,
        'physical_validation': False, 'true_geometry_uncertainty_estimated': False}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args()
    path = record.HERE/'results/audit.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first audit')
    need(record.sha(record.HERE/'results/study.json') == a.study_sha256, 'external study mismatch')
    if a.mode == 'replay': need(record.sha(path) == a.audit_sha256, 'external audit mismatch')
    result = dict(validate(record.load(record.HERE/'results/study.json'), a.freeze_sha256, a.acquisition_sha256), study_sha256=a.study_sha256)
    if a.mode == 'capture': record.write(path, result)
    else: need(path.read_bytes() == record.encoded(result), 'exact audit replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
