"""Exact shared-coordinate optima from ordered channel-separation paths."""
from fractions import Fraction as Q
from itertools import permutations, product
import re

CHANNELS = ['CT', 'CP']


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
                raise ValueError('internal blank row')
            continue
        lex = text.split()
        if len(lex) != 4 or not all(re.fullmatch(r'[+-]?(?:0|[1-9][0-9]*)\.[0-9]+', s) for s in lex):
            raise ValueError('fixed decimal source row')
        x = Q(lex[0]); half = Q(1, 2*10**len(lex[0].split('.')[1]))
        if x < 0 or points and x <= points[-1]['x']:
            raise ValueError('ordered nonnegative J')
        rows.append({'run': run, 'line': line, 'lexemes': lex})
        channels = {}
        for key, word in zip(CHANNELS, lex[1:3], strict=True):
            h = Q(1, 2*10**len(word.split('.')[1])); y = Q(word)
            channels[key] = [y-h, y+h]
        points.append({'id': run+':'+str(line), 'run': run, 'propeller': propeller, 'x': x, 'a': x-half, 'b': x+half, 'channels': channels})
    if not 2 <= len(rows) <= 512:
        raise ValueError('source row count')
    return rows, points


def orders(points, cap=16):
    groups = {}
    for p in sorted(points, key=lambda z: (z['x'], z['id'])):
        groups.setdefault(p['x'], []).append(p)
    parts = list(groups.values())
    if any(len({(p['a'], p['b']) for p in group}) != 1 for group in parts):
        raise ValueError('equal-center boxes differ')
    if any(left[0]['b'] > right[0]['a'] for left, right in zip(parts, parts[1:])):
        raise ValueError('partial overlap outside scope')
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


def cone_values(points, shape, cap, epsilon, coordinates):
    return {channel: [max(p['channels'][channel][0]-epsilon-cap*distance(coordinates[i], coordinates[j], shape)
                         for i, p in enumerate(points)) for j in range(len(points))] for channel in CHANNELS}


def gap_arc(left, right, shape):
    candidates = []
    for channel in CHANNELS:
        candidates.append((left['channels'][channel][0]-right['channels'][channel][1],
                           {'channel': channel, 'lower': left['id'], 'upper': right['id']}))
        if shape == 'LIPSCHITZ':
            candidates.append((right['channels'][channel][0]-left['channels'][channel][1],
                               {'channel': channel, 'lower': right['id'], 'upper': left['id']}))
        elif shape != 'NONINCREASING_LIPSCHITZ':
            raise ValueError('shape')
    value, witness = max(candidates, key=lambda z: z[0])
    return (value, witness) if value > 0 else (Q(0), None)


def optimize_order(points, shape, cap):
    cap = Q(cap)
    if cap < 0:
        raise ValueError('nonnegative slope cap')
    epsilon, dual = Q(0), None
    if cap == 0:
        for channel in CHANNELS:
            low = max(points, key=lambda p: p['channels'][channel][0])
            high = min(points, key=lambda p: p['channels'][channel][1])
            value = (low['channels'][channel][0]-high['channels'][channel][1])/2
            if value > epsilon:
                epsilon, dual = value, {'kind': 'CONSTANT', 'channel': channel, 'lower': low['id'], 'upper': high['id']}
        coordinates = [p['x'] for p in points]
        return {'order': [p['id'] for p in points], 'epsilon': epsilon, 'coordinates': coordinates,
                'values': cone_values(points, shape, cap, epsilon, coordinates), 'dual': dual}
    gaps = {}
    for j, right in enumerate(points):
        for i, left in enumerate(points[:j]):
            gaps[i, j] = gap_arc(left, right, shape)
            if shape == 'NONINCREASING_LIPSCHITZ':
                for channel in CHANNELS:
                    value = (right['channels'][channel][0]-left['channels'][channel][1])/2
                    if value > epsilon:
                        epsilon, dual = value, {'kind': 'MONOTONE_FLOOR', 'channel': channel, 'lower': right['id'], 'upper': left['id']}
    # states[i][m] is the largest path intercept at i with m gap arcs.
    states = []
    for j, p in enumerate(points):
        state = {0: (cap*p['a'], None)}
        for i in range(j):
            gap, arc = gaps[i, j]
            for m, (score, _) in states[i].items():
                if m not in state or score > state[m][0]:
                    state[m] = score, (i, m, None)
                if arc is not None and (m+1 not in state or score+gap > state[m+1][0]):
                    state[m+1] = score+gap, (i, m, arc)
        states.append(state)
        if state[0][0] > cap*p['b']:
            raise ValueError('infeasible coordinate ordering')
        for m, (score, _) in state.items():
            if m and (score-cap*p['b'])/(2*m) > epsilon:
                epsilon = (score-cap*p['b'])/(2*m)
                nodes, arcs = [j], []
                node, count = j, m
                while states[node][count][1] is not None:
                    prior, prior_count, arc = states[node][count][1]
                    arcs.append(arc); nodes.append(prior); node, count = prior, prior_count
                dual = {'kind': 'SPAN', 'nodes': [points[k]['id'] for k in reversed(nodes)], 'arcs': list(reversed(arcs)), 'gap_count': m}
    positions = []
    for j, p in enumerate(points):
        earliest = max([cap*p['a']]+[positions[i]+max(Q(0), gaps[i, j][0]-2*epsilon) for i in range(j)])
        if earliest > cap*p['b']:
            raise ValueError('path optimum failed simultaneous position realization')
        positions.append(earliest)
    coordinates = [x/cap for x in positions]
    return {'order': [p['id'] for p in points], 'epsilon': epsilon, 'coordinates': coordinates,
            'values': cone_values(points, shape, cap, epsilon, coordinates), 'dual': dual}


def worst(points, shape, cap):
    epsilon, channel, witness = Q(0), None, None
    for key in CHANNELS:
        for i, p in enumerate(points):
            for j, q in enumerate(points):
                near = max(Q(0), q['a']-p['b'], p['a']-q['b']) if shape == 'LIPSCHITZ' else max(Q(0), q['a']-p['b'])
                value = (p['channels'][key][0]-q['channels'][key][1]-cap*near)/2
                if value > epsilon:
                    epsilon, channel, witness = value, key, [p['id'], q['id']]
    xs = {p['id']: p['x'] for p in points}; point_map = {p['id']: p for p in points}
    if witness:
        p, q = [point_map[k] for k in witness]
        if shape == 'NONINCREASING_LIPSCHITZ' or p['b'] < q['a']:
            xs[p['id']], xs[q['id']] = p['b'], q['a']
        elif q['b'] < p['a']:
            xs[p['id']], xs[q['id']] = p['a'], q['b']
        else:
            xs[p['id']] = xs[q['id']] = max(p['a'], q['a'])
    coordinates = [xs[p['id']] for p in points]
    return {'epsilon': epsilon, 'channel': channel, 'witness': witness, 'coordinates': coordinates,
            'values': cone_values(points, shape, cap, epsilon, coordinates)}
