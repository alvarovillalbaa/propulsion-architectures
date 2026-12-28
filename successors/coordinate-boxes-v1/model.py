"""Exact coordinate-box optimization with coherent signed graph certificates."""
from fractions import Fraction as Q
from itertools import permutations, product
from math import lcm
import re


def parse(raw, run, propeller):
    if not 0 < len(raw) <= 65536:
        raise ValueError('source byte bound')
    lines = raw.decode('ascii').splitlines()
    if lines[0].split() != ['J', 'CT', 'CP', 'eta']:
        raise ValueError('source columns')
    rows, points = [], []
    for line, text in enumerate(lines[1:], 2):
        if not text.strip():
            if any(s.strip() for s in lines[line:]):
                raise ValueError('internal empty row')
            continue
        lex = text.split()
        if len(lex) != 4 or not all(re.fullmatch(r'[+-]?(?:0|[1-9][0-9]*)\.[0-9]+', s) for s in lex):
            raise ValueError('fixed decimal row')
        x = Q(lex[0]); half = Q(1, 2*10**len(lex[0].split('.')[1]))
        if x < 0 or rows and x <= Q(rows[-1]['lexemes'][0]):
            raise ValueError('ordered nonnegative J')
        rows.append({'run': run, 'line': line, 'lexemes': lex})
        for channel, word in zip(['CT', 'CP'], lex[1:3], strict=True):
            h = Q(1, 2*10**len(word.split('.')[1])); y = Q(word)
            points.append({'id': run+':'+str(line)+':'+channel, 'run': run, 'propeller': propeller, 'channel': channel,
                'x': x, 'a': x-half, 'b': x+half, 'lower': y-h, 'upper': y+h})
    if not 2 <= len(rows) <= 512:
        raise ValueError('source row bound')
    return rows, points


def orders(points, cap=16):
    groups = {}
    for p in sorted(points, key=lambda z: (z['x'], z['id'])):
        groups.setdefault(p['x'], []).append(p)
    parts = list(groups.values())
    for group in parts:
        if len({(p['a'], p['b']) for p in group}) != 1:
            raise ValueError('nonidentical equal-center boxes')
    for left, right in zip(parts, parts[1:]):
        if left[0]['b'] > right[0]['a']:
            raise ValueError('partial coordinate overlap outside scope')
    choices = [list(permutations(group)) for group in parts]
    count = 1
    for c in choices:
        count *= len(c)
    if count > cap:
        raise ValueError('order budget')
    return [[p for group in picked for p in group] for picked in product(*choices)]


def distance(x, y, shape):
    if shape == 'LIPSCHITZ':
        return abs(y-x)
    if shape == 'NONINCREASING_LIPSCHITZ':
        return max(Q(0), y-x)
    raise ValueError('shape')


def pair_optimum(points, shape, cap, mode='fixed'):
    best, witness = Q(0), None
    for i in points:
        for j in points:
            if mode == 'fixed':
                d = distance(i['x'], j['x'], shape)
            elif mode == 'optimistic':
                d = max(abs(j['b']-i['a']), abs(i['b']-j['a'])) if shape == 'LIPSCHITZ' else max(Q(0), j['b']-i['a'])
            elif mode == 'worst':
                d = max(Q(0), j['a']-i['b'], i['a']-j['b']) if shape == 'LIPSCHITZ' else max(Q(0), j['a']-i['b'])
            else:
                raise ValueError('pair mode')
            value = (i['lower']-j['upper']-cap*d)/2
            if value > best:
                best, witness = value, [i['id'], j['id']]
    return best, witness


def graph(points, shape, cap):
    """Return coherent edges (from,to,A,B) for weight A+B*epsilon."""
    if cap <= 0:
        raise ValueError('positive graph slope')
    labels = [kind+':'+p['id']+':'+sign for p in points for kind in ['U', 'V'] for sign in ['+', '-']]
    edges = []
    def two(i, si, j, sj, a, b=0):
        ni, nj = 2*i+(si < 0), 2*j+(sj < 0)
        edges.extend([(nj ^ 1, ni, Q(a), b), (ni ^ 1, nj, Q(a), b)])
    def one(i, sign, a, b=0):
        ni = 2*i+(sign < 0)
        edges.append((ni ^ 1, ni, 2*Q(a), 2*b))
    for k, p in enumerate(points):
        u, v = 2*k, 2*k+1
        factor = 2 if shape == 'LIPSCHITZ' else 1
        two(u, 1, v, 1, factor*cap*p['b'])
        two(u, -1, v, -1, -factor*cap*p['a'])
        if shape == 'LIPSCHITZ':
            two(u, 1, v, -1, 2*p['upper'], 2)
            two(u, -1, v, 1, -2*p['lower'], 2)
        elif shape == 'NONINCREASING_LIPSCHITZ':
            one(v, 1, -p['lower'], 1)
            one(v, -1, p['upper'], 1)
        else:
            raise ValueError('shape')
        if k:
            two(u-2, 1, u, -1, 0)
            two(v-2, 1, v, -1, 0)
    return labels, edges


def bellman_ford(count, edges, epsilon):
    weights = [a+b*epsilon for _, _, a, b in edges]
    scale = lcm(*(w.denominator for w in weights))
    ints = [int(w*scale) for w in weights]
    distances, previous = [0]*count, [None]*count
    changed = None
    for _ in range(count):
        changed = None
        for k, (source, target, _, _) in enumerate(edges):
            candidate = distances[source]+ints[k]
            if distances[target] > candidate:
                distances[target] = candidate; previous[target] = k; changed = target
        if changed is None:
            return [Q(d, scale) for d in distances], None
    node = changed
    for _ in range(count):
        node = edges[previous[node]][0]
    start = node; cycle = []
    while True:
        edge = previous[node]; cycle.append(edge); node = edges[edge][0]
        if node == start:
            break
        if len(cycle) > count:
            raise ValueError('cycle extraction')
    cycle.reverse()
    if sum(weights[k] for k in cycle) >= 0:
        raise ValueError('negative cycle extraction sign')
    return None, cycle


def optimize_order(points, shape, cap, updates=256):
    cap = Q(cap)
    if cap < 0:
        raise ValueError('nonnegative slope')
    if cap == 0:
        epsilon, witness = pair_optimum(points, shape, cap)
        constant = max(p['lower'] for p in points)-epsilon
        return {'order': [p['id'] for p in points], 'epsilon': epsilon, 'coordinates': [p['x'] for p in points],
            'values': [constant]*len(points), 'dual_cycle': None, 'zero_cap_witness': witness, 'cycle_updates': 0}
    labels, edges = graph(points, shape, cap)
    epsilon = Q(0); active = None
    for iteration in range(updates+1):
        potentials, cycle = bellman_ford(len(labels), edges, epsilon)
        if cycle is None:
            folded = [(potentials[k]-potentials[k+1])/2 for k in range(0, len(labels), 2)]
            coordinates, values = [], []
            for k in range(len(points)):
                u, v = folded[2*k:2*k+2]
                coordinates.append((u+v)/(2*cap) if shape == 'LIPSCHITZ' else (u+v)/cap)
                values.append((u-v)/2 if shape == 'LIPSCHITZ' else -v)
            certificate = None if active is None else [[labels[edges[k][0]], labels[edges[k][1]], edges[k][2], edges[k][3]] for k in active]
            return {'order': [p['id'] for p in points], 'epsilon': epsilon, 'coordinates': coordinates, 'values': values,
                'dual_cycle': certificate, 'zero_cap_witness': None, 'cycle_updates': iteration}
        a = sum(edges[k][2] for k in cycle); b = sum(edges[k][3] for k in cycle)
        if b <= 0 or -a/b <= epsilon:
            raise ValueError('nonrelaxable or nonprogressing coordinate cycle')
        epsilon, active = -a/b, cycle
    raise ValueError('cycle update budget exhausted; preserve failure')


def worst_witness(points, shape, cap):
    epsilon, witness = pair_optimum(points, shape, cap, 'worst')
    xs = {p['id']: p['x'] for p in points}
    if witness:
        p, q = [{z['id']: z for z in points}[k] for k in witness]
        if shape == 'NONINCREASING_LIPSCHITZ' or p['b'] < q['a']:
            xs[p['id']], xs[q['id']] = p['b'], q['a']
        elif q['b'] < p['a']:
            xs[p['id']], xs[q['id']] = p['a'], q['b']
        else:
            xs[p['id']] = xs[q['id']] = max(p['a'], q['a'])
    coords = [xs[p['id']] for p in points]
    values = [max(p['lower']-epsilon-cap*distance(xs[p['id']], xs[q['id']], shape) for p in points) for q in points]
    return epsilon, witness, coords, values
