"""Exact serialized static coefficients,low-RPM models and ideal-disk diagnostic."""
from fractions import Fraction as Q
from math import isqrt
import re

SCALE = 10**12
TOKEN = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z')

def parse(raw):
    if len(raw) > 65536: raise ValueError('source byte cap')
    lines = [(i, s.split()) for i, s in enumerate(raw.decode('ascii').splitlines(), 1) if s.strip()]
    if not lines or [s.lower() for s in lines[0][1]] != ['rpm', 'ct', 'cp']: raise ValueError('static RPM CT CPheader')
    rows = []
    for line, tokens in lines[1:]:
        if len(tokens) != 3 or any(len(s) > 32 or not TOKEN.fullmatch(s) or 'e' in s.lower() and abs(int(s.lower().split('e')[1])) > 12 for s in tokens): raise ValueError('three bounded finite numeric source tokens')
        values = [Q(s) for s in tokens]
        if min(values) <= 0: raise ValueError('positive powered-static source required')
        rows.append({'source_line': line, 'rpm': values[0], 'CT': values[1], 'CP': values[2]})
    if not 5 <= len(rows) <= 512 or len({r['rpm'] for r in rows}) < 3: raise ValueError('complete source row/RPMgroup domain')
    return sorted(rows, key=lambda r: (r['rpm'], r['source_line']))

def atan_bounds(inverse, terms):
    x = Q(1, inverse); total = sum(((-1)**k*x**(2*k+1)/(2*k+1) for k in range(terms)), Q(0))
    next_term = (-1)**terms*x**(2*terms+1)/(2*terms+1)
    return min(total, total+next_term), max(total, total+next_term)

def pi_bounds():
    a, b = atan_bounds(5, 48), atan_bounds(239, 48)
    return 16*a[0]-4*b[1], 16*a[1]-4*b[0]

PI = pi_bounds()

def sqrt_bins(lo, hi=None):
    hi = lo if hi is None else hi
    if lo < 0 or hi < lo: raise ValueError('ordered nonnegative square-root interval')
    a = isqrt((lo.numerator*SCALE*SCALE)//lo.denominator)
    b = isqrt((hi.numerator*SCALE*SCALE)//hi.denominator)
    b += b*b*hi.denominator != hi.numerator*SCALE*SCALE
    return [a, b]

def fit(rows):
    n = len(rows); mean_x = sum((r['rpm'] for r in rows), Q(0))/n
    spread = sum(((r['rpm']-mean_x)**2 for r in rows), Q(0))
    if spread <= 0: raise ValueError('two distinct calibration RPMgroups required')
    result = {'constant': {}, 'linear': {}}
    for key in ('CT', 'CP'):
        mean_y = sum((r[key] for r in rows), Q(0))/n
        slope = sum(((r['rpm']-mean_x)*(r[key]-mean_y) for r in rows), Q(0))/spread
        result['constant'][key] = [mean_y, Q(0)]; result['linear'][key] = [mean_y-slope*mean_x, slope]
    return result

def curve(raw):
    rows = parse(raw); cutoff = sorted({r['rpm'] for r in rows})[1]; calibration = [r for r in rows if r['rpm'] <= cutoff]
    models = fit(calibration); output = []; errors = {arm: {k: [] for k in ('CT', 'CP')} for arm in models}
    for row in rows:
        slot = {'source_line': row['source_line'], 'rpm_exact': str(row['rpm']), 'CT_exact': str(row['CT']), 'CP_exact': str(row['CP']),
            'split': 'calibration' if row['rpm'] <= cutoff else 'evaluation',
            'FM_pico': sqrt_bins(2*row['CT']**3/(PI[1]*row['CP']**2), 2*row['CT']**3/(PI[0]*row['CP']**2))}
        for arm, coefficients in models.items():
            values = {}
            for key, (intercept, slope) in coefficients.items():
                predicted = intercept+slope*row['rpm']; relative = predicted/row[key]-1
                values[key+'_prediction_exact'] = str(predicted); values[key+'_relative_error_exact'] = str(relative)
                if slot['split'] == 'evaluation': errors[arm][key].append((predicted-row[key], relative))
            values['positive_powered_static_prediction'] = all(Q(values[k+'_prediction_exact']) > 0 for k in ('CT', 'CP')); slot[arm] = values
        output.append(slot)
    metrics = {}
    for arm, channels in errors.items():
        metrics[arm] = {}
        for key, values in channels.items():
            mse = sum((e*e for e, _ in values), Q(0))/len(values); absolute = [abs(r) for _, r in values]
            metrics[arm][key] = {'evaluation_rows': len(values), 'mean_squared_coefficient_error_exact': str(mse), 'rms_coefficient_error_pico': sqrt_bins(mse),
                'mean_absolute_relative_error_exact': str(sum(absolute, Q(0))/len(values)), 'maximum_absolute_relative_error_exact': str(max(absolute)),
                'within_5percent_max_relative_diagnostic': max(absolute) <= Q(1, 20)}
    return {'status': 'PASS', 'source_rows': len(rows), 'distinct_RPM_groups': len({r['rpm'] for r in rows}), 'calibration_rows': len(calibration), 'evaluation_rows': len(rows)-len(calibration),
        'calibration_RPM_ceiling_exact': str(cutoff), 'models_exact': {a: {k: list(map(str, v)) for k, v in c.items()} for a, c in models.items()}, 'rows': output, 'metrics': metrics,
        'static_propulsive_efficiency_exact': '0', 'FM_proved_greater_than_one_rows': [r['source_line'] for r in output if r['FM_pico'][0] > SCALE],
        'FM_unresolved_at_one_rows': [r['source_line'] for r in output if r['FM_pico'][0] <= SCALE <= r['FM_pico'][1]]}
