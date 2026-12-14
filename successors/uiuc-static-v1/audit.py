"""Independent integer-pair fit,source parser and static-disk arithmetic audit."""
import argparse
from decimal import Decimal
from math import gcd
import re
import sys
import record

class R:
    __slots__ = ('n', 'd')
    def __init__(self, n=0, d=1):
        if isinstance(n, R): self.n, self.d = n.n, n.d; return
        if type(n) is str:
            x = Decimal(n)
            if not x.is_finite(): raise ValueError('finite independent numeric lexeme')
            n, d = x.as_integer_ratio()
        if type(n) is not int or type(d) is not int or d == 0: raise ValueError('integer rational pair')
        if d < 0: n, d = -n, -d
        g = gcd(n, d); self.n, self.d = n//g, d//g
    def __add__(self, b): b = R(b); return R(self.n*b.d+b.n*self.d, self.d*b.d)
    __radd__ = __add__
    def __neg__(self): return R(-self.n, self.d)
    def __sub__(self, b): return self+-R(b)
    def __rsub__(self, b): return R(b)+-self
    def __mul__(self, b): b = R(b); return R(self.n*b.n, self.d*b.d)
    __rmul__ = __mul__
    def __truediv__(self, b): b = R(b); return R(self.n*b.d, self.d*b.n)
    def __rtruediv__(self, b): return R(b)/self
    def __pow__(self, p): return R(self.n**p, self.d**p)
    def __abs__(self): return R(abs(self.n), self.d)
    def __lt__(self, b): b = R(b); return self.n*b.d < b.n*self.d
    def __le__(self, b): b = R(b); return self.n*b.d <= b.n*self.d
    def __gt__(self, b): return R(b) < self
    def __ge__(self, b): return R(b) <= self
    def __eq__(self, b):
        if not isinstance(b, (R, int)): return False
        b = R(b); return (self.n, self.d) == (b.n, b.d)
    def __hash__(self): return hash((self.n, self.d))
    def __str__(self): return str(self.n) if self.d == 1 else str(self.n)+'/'+str(self.d)

def need(condition, reason):
    if not condition: raise ValueError(reason)

def parse(raw):
    need(len(raw) <= 65536, 'independent source cap'); rows = []; header = False
    for line, text in enumerate(raw.decode('ascii').splitlines(), 1):
        tokens = text.split()
        if not tokens: continue
        if not header:
            need(tuple(t.casefold() for t in tokens) == ('rpm', 'ct', 'cp'), 'independent static header'); header = True; continue
        need(len(tokens) == 3 and all(len(t) <= 32 and re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?', t) and ('e' not in t.casefold() or abs(int(t.casefold().split('e')[1])) <= 12) for t in tokens), 'independent bounded numeric columns')
        a, b, c = map(R, tokens); need(min(a, b, c) > 0, 'independent powered-static domain')
        rows.append((a, line, b, c))
    need(5 <= len(rows) <= 512 and len({r[0] for r in rows}) >= 3, 'independent complete curve/RPMgroups')
    return sorted(rows)

def atan_bounds(inverse):
    x = R(1, inverse); power = x; total = R(0)
    for k in range(128):
        total += power/(2*k+1) if k%2 == 0 else -power/(2*k+1); power *= x*x
    next_term = power/257
    return total, total+next_term

def pi_bounds():
    a, b = atan_bounds(2), atan_bounds(3)
    return 4*(a[0]+b[0]), 4*(a[1]+b[1])

PI = pi_bounds(); SCALE = 10**12

def sqrt_bins(lo, hi=None):
    hi = lo if hi is None else hi; need(0 <= lo <= hi, 'independent squared interval')
    def floor(value):
        left, right = 0, 1; n, d = value.n*SCALE*SCALE, value.d
        while right*right*d <= n: right *= 2
        while right-left > 1:
            mid = (left+right)//2
            if mid*mid*d <= n: left = mid
            else: right = mid
        return left
    a, b = floor(lo), floor(hi)
    return [a, b+int(b*b*hi.d != hi.n*SCALE*SCALE)]

def curve(raw):
    rows = parse(raw); speeds = sorted({r[0] for r in rows}); cutoff = speeds[1]
    groups = [[r for r in rows if r[0] == speed] for speed in speeds[:2]]; calibration = groups[0]+groups[1]
    models = {'constant': {}, 'linear': {}}
    for name, index in [('CT', 2), ('CP', 3)]:
        mean1, mean2 = (sum((r[index] for r in group), R(0))/len(group) for group in groups)
        slope = (mean2-mean1)/(speeds[1]-speeds[0]); intercept = mean1-slope*speeds[0]
        models['linear'][name] = (intercept, slope); models['constant'][name] = (sum((r[index] for r in calibration), R(0))/len(calibration), R(0))
    output = []; errors = {a: {k: [] for k in ('CT', 'CP')} for a in models}
    for rpm, line, ct, cp in rows:
        slot = {'source_line': line, 'rpm_exact': str(rpm), 'CT_exact': str(ct), 'CP_exact': str(cp), 'split': 'calibration' if rpm <= cutoff else 'evaluation',
            'FM_pico': sqrt_bins(2*ct**3/(PI[1]*cp**2), 2*ct**3/(PI[0]*cp**2))}
        for arm, coefficients in models.items():
            values = {}; predictions = []
            for key, observed in [('CT', ct), ('CP', cp)]:
                intercept, slope = coefficients[key]; pred = intercept+slope*rpm; relative = pred/observed-1; predictions.append(pred)
                values[key+'_prediction_exact'] = str(pred); values[key+'_relative_error_exact'] = str(relative)
                if slot['split'] == 'evaluation': errors[arm][key].append((pred-observed, relative))
            values['positive_powered_static_prediction'] = min(predictions) > 0; slot[arm] = values
        output.append(slot)
    metrics = {}
    for arm, channels in errors.items():
        metrics[arm] = {}
        for key, values in channels.items():
            mse = sum((v[0]*v[0] for v in values), R(0))/len(values); absolute = [abs(v[1]) for v in values]
            metrics[arm][key] = {'evaluation_rows': len(values), 'mean_squared_coefficient_error_exact': str(mse), 'rms_coefficient_error_pico': sqrt_bins(mse),
                'mean_absolute_relative_error_exact': str(sum(absolute, R(0))/len(values)), 'maximum_absolute_relative_error_exact': str(max(absolute)),
                'within_5percent_max_relative_diagnostic': max(absolute) <= R(1, 20)}
    return {'status': 'PASS', 'source_rows': len(rows), 'distinct_RPM_groups': len(speeds), 'calibration_rows': len(calibration), 'evaluation_rows': len(rows)-len(calibration),
        'calibration_RPM_ceiling_exact': str(cutoff), 'models_exact': {a: {k: list(map(str, v)) for k, v in c.items()} for a, c in models.items()}, 'rows': output, 'metrics': metrics,
        'static_propulsive_efficiency_exact': '0', 'FM_proved_greater_than_one_rows': [r['source_line'] for r in output if r['FM_pico'][0] > SCALE],
        'FM_unresolved_at_one_rows': [r['source_line'] for r in output if r['FM_pico'][0] <= SCALE <= r['FM_pico'][1]]}

def verify(report, pin, acquisition_sha, study_sha):
    record.checked(pin); need(record.sha(record.HERE/'results/acquisition.json') == acquisition_sha, 'independent acquisition pin')
    expected = {'version': record.VERSION, 'freeze_sha256': pin, 'acquisition_sha256': acquisition_sha, 'status': 'PASS',
        'source_evidence_class': 'published_measurements', 'new_primary_measurements': 0, 'globally_untouched_holdout': False,
        'independent_specimen_or_lot_validation': False, 'physical_uncertainty_enclosed': False, 'material_or_rotor_qualification': False,
        'original_system_or_mechanics_model_changed': False, 'operating_authority': 'none'}
    need(set(report) == set(expected)|{'curves'}, 'complete static report fields')
    for k, v in expected.items(): need(type(report[k]) is type(v) and report[k] == v, 'static report metadata:'+k)
    acquired = record.load(record.HERE/'results/acquisition.json'); specs = record.load(record.HERE/'requests.json')['curves']
    need(acquired['status'] == 'PASS' and acquired['data_GETs'] == 3 and acquired['automatic_retries'] == 0 and len(report['curves']) == len(acquired['rows']) == len(specs) == 3, 'complete static source schedule')
    rows = calibration = evaluation = 0
    for supplied, source, spec in zip(report['curves'], acquired['rows'], specs, strict=True):
        need(supplied['id'] == source['id'] == spec['id'] and source['url'] == spec['url'], 'independent source URL/id')
        path = record.HERE/source['body']['path']; need(path.parent == record.HERE/'raw' and not path.is_symlink() and record.sha(path) == supplied['raw_sha256'] == source['body']['sha256'], 'independent static raw hash')
        expected_curve = {'id': spec['id'], 'raw_sha256': record.sha(path), **curve(path.read_bytes())}
        need(supplied == expected_curve, 'every static line,split,model,FM,metric and decision')
        rows += expected_curve['source_rows']; calibration += expected_curve['calibration_rows']; evaluation += expected_curve['evaluation_rows']
    need(not {'model', 'study'}.intersection(sys.modules), 'primary model/study imports')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'acquisition_sha256': acquisition_sha, 'study_sha256': study_sha,
        'counts': {'source_rows': rows, 'calibration_rows': calibration, 'evaluation_rows': evaluation, 'row_model_predictions': 2*rows,
                   'evaluation_coefficient_errors': 4*evaluation, 'FM_enclosures': rows, 'model_channel_metrics': 12},
        'primary_model_or_study_imported': False, 'integer_pair_group_mean_fit_and_root_bisection': True, 'independent_pi_identity': '4*(atan(1/2)+atan(1/3))',
        'shared_written_source_semantics_and_model_equations': True, 'network_calls': 0, 'physical_validation': False, 'operating_authority': 'none'}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=('capture', 'replay')); p.add_argument('--freeze-sha256', required=True); p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args()
    original, target = record.HERE/'results/study.json', record.HERE/'results/audit.json'
    need(record.sha(original) == a.study_sha256, 'external study hash'); need(a.mode != 'capture' or not target.exists(), 'preserve first independent audit')
    if a.mode == 'replay': need(record.sha(target) == a.audit_sha256, 'external audit hash')
    value = verify(record.load(original), a.freeze_sha256, a.acquisition_sha256, a.study_sha256)
    if a.mode == 'capture': record.write(target, value)
    else: need(target.read_bytes() == record.encoded(value), 'byte-exact static audit replay')
    print({'status': 'PASS', 'sha256': record.sha(target), 'mode': a.mode, 'counts': value['counts']})
