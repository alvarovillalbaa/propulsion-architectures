"""Exact piecewise-linear chord comparison; no aerodynamic law is inferred."""
from fractions import Fraction as Q
import re

NUMBER = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?\Z')
APC_FIELDS = ['station_in', 'chord_in', 'pitch_quoted', 'pitch_le_te', 'pitch_prather', 'sweep_in', 'rake_in',
              'thickness_ratio', 'twist_deg', 'max_thickness_in', 'cross_section_in2', 'zhigh_in', 'cgy_in', 'cgz_in']


def numbers(tokens):
    if not all(NUMBER.fullmatch(t) for t in tokens): raise ValueError('numeric lexeme')
    return list(map(Q, tokens))


def parse(raw, spec):
    lines = raw.decode('ascii').splitlines(); rows = []
    if spec['kind'] == 'uiuc':
        if not lines or lines[0].split() != ['r/R', 'c/R', 'beta']: raise ValueError('UIUC header')
        for line_no, line in enumerate(lines[1:], 2):
            if not line.strip(): continue
            v = numbers(line.split())
            if len(v) != 3: raise ValueError('UIUC columns')
            rows.append({'record_id': spec['id']+':line:'+str(line_no), 'line': line_no,
                'x': v[0], 'y': v[1], 'source_values': dict(zip(['r_over_R', 'c_over_R', 'beta'], v, strict=True))})
        metadata = {'kind': 'uiuc', 'radius_in': None, 'blade_count': None, 'beta_datum': 'not established by this table'}
    else:
        if not lines or lines[0].split()[0] != spec['label']: raise ValueError('APC identity')
        heads = [i for i, line in enumerate(lines) if line.split()[:2] == ['STATION', 'CHORD'] and 'TWIST' in line]
        if len(heads) != 1: raise ValueError('APC table header')
        radius = re.findall(r'^\s*RADIUS:\s*([\d.]+)\s+PROPELLER RADIUS \(IN\)\s*$', raw.decode('ascii'), re.M)
        blades = re.findall(r'^\s*BLADES:\s*(\d+)\s+NUMBER OF BLADES\s*$', raw.decode('ascii'), re.M)
        if len(radius) != 1 or len(blades) != 1 or Q(radius[0]) <= 0 or int(blades[0]) <= 0: raise ValueError('APC radius/blades')
        R = Q(radius[0]); start = heads[0]+2
        if '(DEG)' not in lines[start-1] or '(IN**2)' not in lines[start-1]: raise ValueError('APC units')
        for i in range(start, len(lines)):
            if not lines[i].strip(): break
            v = numbers(lines[i].split())
            if len(v) != 14: raise ValueError('APC columns')
            rows.append({'record_id': spec['id']+':line:'+str(i+1), 'line': i+1, 'x': v[0]/R, 'y': v[1]/R,
                         'source_values': dict(zip(APC_FIELDS, v, strict=True))})
        metadata = {'kind': 'apc', 'radius_in': R, 'blade_count': int(blades[0]), 'version_line': lines[1].strip(),
                    'simulation_date_line': lines[2].strip(), 'twist_datum': 'mold LE/TE parting lines; not equated to UIUC beta'}
    if len(rows) < 3 or any(not 0 <= r['x'] <= 1 or r['y'] <= 0 for r in rows): raise ValueError('geometry domain')
    if any(a['x'] >= b['x'] for a, b in zip(rows, rows[1:])): raise ValueError('ordered distinct stations')
    return {'id': spec['id'], 'pair': spec['pair'], 'metadata': metadata, 'rows': rows}


def interpolate(rows, x):
    if not rows[0]['x'] <= x <= rows[-1]['x']: raise ValueError('no extrapolation')
    for a, b in zip(rows, rows[1:]):
        if a['x'] <= x <= b['x']:
            return a['y']+(b['y']-a['y'])*(x-a['x'])/(b['x']-a['x'])
    raise ValueError('interpolation interval')


def affine(a, b, u, v):
    m = (v-u)/(b-a)
    return [u-m*a, m]


def integral(coeff, a, b, weight=0):
    return sum((c*(b**(j+weight+1)-a**(j+weight+1))/Q(j+weight+1) for j, c in enumerate(coeff)), Q(0))


def compare(uiuc, apc, pair):
    u, v = uiuc['rows'], apc['rows']; lo = max(u[0]['x'], v[0]['x']); hi = min(u[-1]['x'], v[-1]['x'])
    if lo >= hi: raise ValueError('no common radial span')
    knots = sorted({lo, hi}|{r['x'] for rows in [u, v] for r in rows if lo <= r['x'] <= hi})
    points = [{'x': x, 'uiuc_y': interpolate(u, x), 'apc_y': interpolate(v, x),
               'difference': interpolate(v, x)-interpolate(u, x)} for x in knots]
    cells = []; moments = {'uiuc': [Q(0)]*4, 'apc': [Q(0)]*4}; signed = absolute = square = Q(0)
    for left, right in zip(points, points[1:]):
        a, b = left['x'], right['x']; cu = affine(a, b, left['uiuc_y'], right['uiuc_y']); cv = affine(a, b, left['apc_y'], right['apc_y'])
        diff = [cv[0]-cu[0], cv[1]-cu[1]]; crossing = -diff[0]/diff[1] if diff[1] else None
        crossing = crossing if crossing is not None and a < crossing < b else None
        signed_cell = integral(diff, a, b)
        absolute_cell = abs(signed_cell) if crossing is None else abs(integral(diff, a, crossing))+abs(integral(diff, crossing, b))
        square_cell = integral([diff[0]**2, 2*diff[0]*diff[1], diff[1]**2], a, b)
        m = {key: [integral(c, a, b, k) for k in range(4)] for key, c in [('uiuc', cu), ('apc', cv)]}
        for key in m:
            for k in range(4): moments[key][k] += m[key][k]
        signed += signed_cell; absolute += absolute_cell; square += square_cell
        cells.append({'a': a, 'b': b, 'uiuc_affine': cu, 'apc_affine': cv, 'difference_affine': diff, 'interior_zero': crossing,
                      'signed_integral': signed_cell, 'absolute_integral': absolute_cell, 'square_integral': square_cell, 'moments': m})
    peak = max(abs(p['difference']) for p in points)
    return {'pair': pair, 'status': 'COMPARED', 'common_domain': [lo, hi], 'points': points, 'cells': cells,
        'moments': moments, 'signed_integral': signed, 'absolute_integral': absolute, 'mean_square_difference': square/(hi-lo),
        'relative_signed_chord_integral': signed/moments['uiuc'][0], 'relative_L1_chord_integral': absolute/moments['uiuc'][0],
        'maximum_absolute_difference': peak, 'maximizers_x': [p['x'] for p in points if abs(p['difference']) == peak],
        'minimum_combined_uniform_allowance': peak, 'minimum_equal_per_source_allowance': peak/2,
        'serialized_profiles_identical': peak == 0, 'physical_specimen_correspondence': 'UNVERIFIED',
        'true_geometry_uncertainty': 'NOT_ESTABLISHED', 'physical_angle_comparison': 'NOT_ADMITTED_datum_unverified'}
