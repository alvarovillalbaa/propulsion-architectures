"""Exact source intervals, cone extension and complete affine upper hulls."""
from fractions import Fraction as Q
import re

NUMBER = re.compile(r'[+-]?(?:0|[1-9][0-9]*)\.[0-9]+\Z')


def parse(raw, run, propeller):
    if not 0 < len(raw) <= 65536:
        raise ValueError('source size')
    lines = raw.decode('ascii').splitlines()
    if not lines or lines[0].split() != ['J', 'CT', 'CP', 'eta']:
        raise ValueError('source header')
    rows, points = [], []
    for line, text in enumerate(lines[1:], 2):
        if not text.strip():
            if any(x.strip() for x in lines[line:]):
                raise ValueError('internal empty source row')
            continue
        lex = text.split()
        if len(lex) != 4 or not all(NUMBER.fullmatch(x) for x in lex):
            raise ValueError('fixed decimal row')
        x = Q(lex[0])
        if x < 0 or rows and x <= Q(rows[-1]['lexemes'][0]):
            raise ValueError('ordered nonnegative coordinate')
        rows.append({'run': run, 'line': line, 'lexemes': lex})
        for channel, word in zip(['CT', 'CP'], lex[1:3], strict=True):
            half = Q(1, 2*10**len(word.split('.')[1])); y = Q(word)
            points.append({'id': run+':'+str(line)+':'+channel, 'run': run, 'propeller': propeller,
                           'channel': channel, 'x': x, 'lower': y-half, 'upper': y+half})
    if not 2 <= len(rows) <= 512:
        raise ValueError('row count')
    return rows, points


def distance(x, y, shape):
    if shape == 'LIPSCHITZ':
        return abs(y-x)
    if shape == 'NONINCREASING_LIPSCHITZ':
        return max(y-x, Q(0))
    raise ValueError('shape family')


def constraints(points, shape):
    return [{'a': (i['lower']-j['upper'])/2, 'b': -distance(i['x'], j['x'], shape)/2,
             'witness': [i['id'], j['id']]} for i in points for j in points] + [{'a': Q(0), 'b': Q(0), 'witness': None}]


def hull(lines):
    by_slope = {}
    for line in lines:
        old = by_slope.get(line['b'])
        if old is None or line['a'] > old['a']:
            by_slope[line['b']] = line
    stack = []
    for line in sorted(by_slope.values(), key=lambda z: z['b']):
        start = None
        while stack:
            previous = stack[-1]
            start = (previous['a']-line['a'])/(line['b']-previous['b'])
            if previous['start'] is None or start > previous['start']:
                break
            stack.pop()
        stack.append({**line, 'start': start if stack else None})
    out = []
    for k, line in enumerate(stack):
        end = stack[k+1]['start'] if k+1 < len(stack) else None
        if end is not None and end <= 0:
            continue
        begin = max(Q(0), line['start']) if line['start'] is not None else Q(0)
        out.append({'L_lo': begin, 'L_hi': end, 'a': line['a'], 'b': line['b'], 'witness': line['witness']})
    return out


def optimum(lines, cap):
    cap = Q(cap)
    if cap < 0:
        raise ValueError('nonnegative slope cap')
    active = max(lines, key=lambda z: z['a']+z['b']*cap)
    epsilon = active['a']+active['b']*cap
    return epsilon, active['witness'] if epsilon > 0 else None


def primal(points, shape, cap, epsilon):
    return [max(i['lower']-epsilon-cap*distance(i['x'], j['x'], shape) for i in points) for j in points]


def minimum_slope(lines, epsilon):
    epsilon = Q(epsilon)
    if epsilon < 0:
        raise ValueError('nonnegative extra allowance')
    for line in lines:
        if line['b'] == 0 and line['a'] > epsilon:
            return {'epsilon': epsilon, 'status': 'IMPOSSIBLE_FOR_ANY_L', 'minimum_L': None, 'witness': line['witness'], 'values': None}
    active = max((line for line in lines if line['b'] < 0), key=lambda z: (z['a']-epsilon)/(-z['b']), default=None)
    cap = max(Q(0), (active['a']-epsilon)/(-active['b'])) if active else Q(0)
    return {'epsilon': epsilon, 'status': 'FEASIBLE_WITH_FINITE_L', 'minimum_L': cap,
            'witness': active['witness'] if cap > 0 else None}
