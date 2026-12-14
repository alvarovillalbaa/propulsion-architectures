"""Exact printed-coefficient arithmetic and complete interpolant extrema."""
from fractions import Fraction as Q
from math import isqrt
import re

NUMBER = re.compile(r'[+-]?(?:0|[1-9][0-9]*)\.[0-9]+\Z')


def parse(raw):
    if not 0 < len(raw) <= 65536: raise ValueError('source byte bound')
    lines = raw.decode('ascii').splitlines()
    if not lines or lines[0].split() != ['J', 'CT', 'CP', 'eta']: raise ValueError('column header')
    rows = []
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            if any(t.strip() for t in lines[n:]): raise ValueError('internal blank row')
            continue
        fields = line.split()
        if len(fields) != 4 or not all(NUMBER.fullmatch(x) for x in fields): raise ValueError('numeric row')
        vals = list(map(Q, fields))
        if vals[0] < 0 or rows and vals[0] <= rows[-1]['values'][0]: raise ValueError('ordered nonnegative J')
        rows.append({'line': n, 'lexemes': fields, 'values': vals})
    if not 2 <= len(rows) <= 512: raise ValueError('row bound')
    return rows


def mul(x, y):
    p = [a*b for a in x for b in y]; return [min(p), max(p)]


def div(x, y):
    if y[0] <= 0 <= y[1]: raise ValueError('zero denominator box')
    return mul(x, [1/y[1], 1/y[0]])


def rounding(s):
    q = Q(s); half = Q(1, 2*10**len(s.split('.')[1])); return [q-half, q+half]


def root(q, bits=100):
    if q < 0: raise ValueError('negative square root')
    scale = 2**bits; n = isqrt(q.numerator*scale*scale//q.denominator)
    lo = Q(n, scale); return [lo, lo if lo*lo == q else Q(n+1, scale)]


def atan_inv(n, terms):
    s = sum((Q((-1)**k, (2*k+1)*n**(2*k+1)) for k in range(terms)), Q(0))
    t = Q((-1)**terms, (2*terms+1)*n**(2*terms+1)); return [min(s, s+t), max(s, s+t)]


def pi_box():
    a, b = atan_inv(5, 80), atan_inv(239, 30)
    return [16*a[0]-4*b[1], 16*a[1]-4*b[0]]


def point(row, pi):
    j, ct, cp, eta = row['values']; boxes = list(map(rounding, row['lexemes']))
    computed = None if cp == 0 else j*ct/cp
    if boxes[2][0] <= 0 <= boxes[2][1]:
        rb = None; consistent = None
    else:
        rb = div(mul(boxes[0], boxes[1]), boxes[2])
        consistent = max(rb[0], boxes[3][0]) <= min(rb[1], boxes[3][1])
    out = {'line': row['line'], 'lexemes': row['lexemes'], 'values': row['values'], 'eta_from_printed_coefficients': computed,
        'eta_minus_published': None if cp == 0 else computed-eta, 'rounding_eta_box': rb, 'rounding_compatible': consistent,
        'regime': 'PROPULSIVE' if j >= 0 and ct > 0 and cp > 0 else 'OUTSIDE_POSITIVE_THRUST_POWER', 'ideal_CP': None, 'CP_minus_ideal': None, 'ideal_gap_status': 'NOT_APPLICABLE'}
    if out['regime'] == 'PROPULSIVE':
        radical = [root(j*j+8*ct/pi[1])[0], root(j*j+8*ct/pi[0])[1]]
        ideal = [ct*(j+r)/2 for r in radical]; gap = [cp-ideal[1], cp-ideal[0]]
        out.update(ideal_CP=ideal, CP_minus_ideal=gap, ideal_gap_status='POSITIVE' if gap[0] > 0 else 'NEGATIVE' if gap[1] < 0 else 'UNRESOLVED')
    return out


def eta_box(x, a, b, c, d):
    ct = sorted([a*t+b for t in x]); cp = sorted([c*t+d for t in x])
    return div(mul(x, ct), cp)


def segment(left, right):
    x0, t0, p0, _ = left['values']; x1, t1, p1, _ = right['values']
    a = (t1-t0)/(x1-x0); b = t0-a*x0; c = (p1-p0)/(x1-x0); d = p0-c*x0
    out = {'source_lines': [left['line'], right['line']], 'source_J': [x0, x1], 'coefficients': [a, b, c, d], 'domain': None, 'status': '', 'candidates': []}
    if min(p0, p1) <= 0: out['status'] = 'EXCLUDED_NONPOSITIVE_POWER'; return out
    if max(t0, t1) < 0: out['status'] = 'EXCLUDED_NEGATIVE_THRUST'; return out
    lo, hi = x0, x1
    if t0 < 0: lo = -b/a
    if t1 < 0: hi = -b/a
    out.update(domain=[lo, hi], status='ADMITTED')
    def derivative(x): return a*c*x*x+2*a*d*x+b*d
    candidates = [{'kind': 'LEFT_ENDPOINT', 'J': [lo, lo], 'eta': [lo*(a*lo+b)/(c*lo+d)]*2},
        {'kind': 'RIGHT_ENDPOINT', 'J': [hi, hi], 'eta': [hi*(a*hi+b)/(c*hi+d)]*2}]
    if a < 0 and derivative(lo) > 0 > derivative(hi):
        l, h = lo, hi; steps = 0
        while h-l > Q(1, 2**48):
            mid = (l+h)/2; z = derivative(mid); steps += 1
            if z == 0: l = h = mid; break
            if z > 0: l = mid
            else: h = mid
        candidates.append({'kind': 'INTERIOR_MAXIMUM', 'J': [l, h], 'eta': eta_box([l, h], a, b, c, d),
            'derivative_endpoints': [derivative(l), derivative(h)], 'bisections': steps})
    out['candidates'] = candidates
    return out


def curve(rows, pi):
    points = [point(r, pi) for r in rows]
    cells = [segment(l, r) for l, r in zip(rows, rows[1:])]
    candidates = [(i, c) for i, cell in enumerate(cells) for c in cell['candidates']]
    if not candidates: peak = None
    else:
        low = max(c['eta'][0] for _, c in candidates); high = max(c['eta'][1] for _, c in candidates)
        winners = [{'cell': i, **c} for i, c in candidates if c['eta'][1] >= low]
        sample = max(p['eta_from_printed_coefficients'] for p in points if p['regime'] == 'PROPULSIVE')
        peak = {'eta': [low, high], 'candidates': winners, 'sampled_max_eta': sample, 'gain_over_sampled_max': [low-sample, high-sample],
            'at_observed_support_boundary': any(c['J'][0] == c['J'][1] and c['J'][0] in (rows[0]['values'][0], rows[-1]['values'][0]) for _, c in candidates if c['eta'][1] >= low)}
    return {'J_support': [rows[0]['values'][0], rows[-1]['values'][0]], 'rows': points, 'cells': cells, 'interpolant_peak': peak}


def pack(x):
    if isinstance(x, Q): return str(x)
    if isinstance(x, dict): return {k: pack(v) for k, v in x.items()}
    if isinstance(x, list): return list(map(pack, x))
    return x
