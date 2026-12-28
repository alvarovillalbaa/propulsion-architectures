"""Independent source/order parsing and original shared-coordinate certificates.

Imports no primary model,DP,cone builder or study. Written interval-extension
theory,ancestor phase proofs and exact-rational arithmetic remain shared.
"""
import argparse
from decimal import Decimal
from fractions import Fraction as Q
import re
from record import HERE, PARENT, RAW, VERSION, checked, encoded, load, pack, sha, write

CHANNELS = ['CT', 'CP']


def demand(ok, message):
    if not ok:
        raise ValueError(message)


def sources(inp):
    rows, points = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            data = (RAW / (run+'.txt')).read_bytes()
            demand(0 < len(data) <= 65536 and all(c < 128 for c in data), 'source ASCII/size')
            lines = data.decode('ascii').splitlines(); demand(re.findall(r'\S+', lines[0]) == ['J', 'CT', 'CP', 'eta'], 'source header')
            previous = None; trailing = False; count = 0
            for number, line in enumerate(lines[1:], 2):
                if not line.strip():
                    trailing = True; continue
                words = re.findall(r'\S+', line)
                demand(not trailing and len(words) == 4 and all(re.fullmatch(r'[+-]?(0|[1-9]\d*)\.\d+', w) for w in words), 'source fixed decimal')
                values = list(map(lambda s: Q(Decimal(s)), words)); x = values[0]
                demand(x >= 0 and (previous is None or x > previous), 'source ordered coordinate')
                previous = x; count += 1
                h = Q(1, 2*10**(-Decimal(words[0]).as_tuple().exponent)); channels = {}
                for index, key in [(1, 'CT'), (2, 'CP')]:
                    half = Q(1, 2*10**(-Decimal(words[index]).as_tuple().exponent))
                    channels[key] = [values[index]-half, values[index]+half]
                rows.append({'run': run, 'line': number, 'lexemes': words})
                points.append({'id': run+':'+str(number), 'run': run, 'propeller': pair['id'], 'x': x, 'a': x-h, 'b': x+h, 'channels': channels})
            demand(2 <= count <= 512, 'source row count')
    return rows, points


def all_orders(points, cap):
    for i in points:
        for j in points:
            demand((i['a'], i['b']) == (j['a'], j['b']) if i['x'] == j['x'] else i['b'] <= j['a'] if i['x'] < j['x'] else j['b'] <= i['a'], 'order overlap scope')
    precedes = {p['id']: {q['id'] for q in points if q['x'] < p['x']} for p in points}; result = []
    def visit(done, left):
        if not left:
            result.append(tuple(done)); demand(len(result) <= cap, 'order cap'); return
        for name in sorted(left):
            if not precedes[name].intersection(left):
                visit(done+[name], left-{name})
    visit([], {p['id'] for p in points}); return set(result)


def cost(x, y, shape):
    return abs(y-x) if shape == 'LIPSCHITZ' else max(Q(0), y-x)


def primal(points, shape, cap, epsilon, coordinates, values, ordered=False, channels=CHANNELS):
    demand(isinstance(coordinates, list) and len(coordinates) == len(points) and isinstance(values, dict) and set(values) == set(channels), 'one shared vector/channel denominator')
    xs = list(map(Q, coordinates))
    for p, x in zip(points, xs, strict=True):
        demand(p['a'] <= x <= p['b'], 'shared coordinate outside printing box')
    if ordered:
        demand(all(x <= y for x, y in zip(xs, xs[1:])), 'ordered shared coordinates')
    checks = len(points)
    for key in channels:
        demand(isinstance(values[key], list) and len(values[key]) == len(points), 'coefficient vector denominator')
        ys = list(map(Q, values[key]))
        for p, y in zip(points, ys, strict=True):
            lo, hi = p['channels'][key]; demand(lo-epsilon <= y <= hi+epsilon, 'channel printing interval')
        for i in range(len(points)):
            for j in range(len(points)):
                demand(ys[i]-ys[j] <= cap*cost(xs[i], xs[j], shape), 'shared-coordinate channel shape/slope')
        checks += len(points)+len(points)**2
    return checks


def certificate(cert, points, shape, cap):
    demand(set(cert) == {'order', 'epsilon', 'coordinates', 'values', 'dual'}, 'order certificate keys')
    point_map = {p['id']: p for p in points}
    demand(isinstance(cert['order'], list) and len(cert['order']) == len(points) and set(cert['order']) == set(point_map), 'complete order identity')
    pts = [point_map[k] for k in cert['order']]; epsilon = Q(cert['epsilon']); demand(epsilon >= 0, 'nonnegative allowance')
    checks = primal(pts, shape, cap, epsilon, cert['coordinates'], cert['values'], ordered=True)
    dual = cert['dual']
    if epsilon == 0:
        demand(dual is None, 'zero optimum uses nonnegativity'); return checks, 0
    demand(isinstance(dual, dict) and 'kind' in dual, 'positive optimum lower certificate')
    if dual['kind'] in ['CONSTANT', 'MONOTONE_FLOOR']:
        demand(set(dual) == {'kind', 'channel', 'lower', 'upper'} and dual['channel'] in CHANNELS and dual['lower'] in point_map and dual['upper'] in point_map, 'floor/constant identity')
        key = dual['channel']; a, b = point_map[dual['lower']], point_map[dual['upper']]
        if dual['kind'] == 'CONSTANT':
            demand(cap == 0, 'constant certificate requires zero cap')
        else:
            demand(cap > 0 and shape == 'NONINCREASING_LIPSCHITZ' and cert['order'].index(a['id']) > cert['order'].index(b['id']), 'monotone floor orientation')
        demand((a['channels'][key][0]-b['channels'][key][1])/2 == epsilon, 'tight constant/floor lower bound')
        return checks, 1
    demand(dual['kind'] == 'SPAN' and cap > 0 and set(dual) == {'kind', 'nodes', 'arcs', 'gap_count'}, 'span certificate keys')
    nodes, arcs = dual['nodes'], dual['arcs']
    demand(isinstance(nodes, list) and len(nodes) >= 2 and len(arcs) == len(nodes)-1 and all(k in point_map for k in nodes), 'span path coverage')
    positions = [cert['order'].index(name) for name in nodes]
    demand(all(a < b for a, b in zip(positions, positions[1:])), 'span respects common order')
    count = 0; total = Q(0)
    for left, right, arc in zip(nodes[:-1], nodes[1:], arcs, strict=True):
        if arc is None:
            continue
        demand(isinstance(arc, dict) and set(arc) == {'channel', 'lower', 'upper'} and arc['channel'] in CHANNELS, 'span gap encoding')
        demand({arc['lower'], arc['upper']} == {left, right}, 'span gap endpoints')
        if shape == 'NONINCREASING_LIPSCHITZ':
            demand((arc['lower'], arc['upper']) == (left, right), 'falling gap orientation')
        key = arc['channel']; gap = point_map[arc['lower']]['channels'][key][0]-point_map[arc['upper']]['channels'][key][1]
        demand(gap > 0, 'positive gap lower certificate'); total += gap; count += 1
    demand(type(dual['gap_count']) is int and dual['gap_count'] == count and count > 0, 'span gap denominator')
    start, end = point_map[nodes[0]], point_map[nodes[-1]]
    demand(cap*start['a']+total-cap*end['b'] == 2*count*epsilon, 'tight shared span lower bound')
    return checks, len(arcs)


def pair_extrema(points, shape, cap):
    fixed, upper = Q(0), Q(0)
    for key in CHANNELS:
        for p in points:
            for q in points:
                gap = p['channels'][key][0]-q['channels'][key][1]
                near = max(Q(0), q['a']-p['b'], p['a']-q['b']) if shape == 'LIPSCHITZ' else max(Q(0), q['a']-p['b'])
                fixed = max(fixed, (gap-cap*cost(p['x'], q['x'], shape))/2)
                upper = max(upper, (gap-cap*near)/2)
    return fixed, upper


def verify(report, pin, study_pin):
    protocol = checked(pin); inp = load(HERE / 'inputs.json'); parent = load(PARENT / 'results/study.json')
    demand(set(report) == {'version', 'freeze_sha256', 'inputs_sha256', 'parent_study_sha256', 'classification', 'rows', 'points', 'families', 'authored_counterexamples', 'summary', 'limits'}, 'report keys')
    demand(report['version'] == VERSION and report['freeze_sha256'] == pin and report['inputs_sha256'] == sha(HERE / 'inputs.json') and report['parent_study_sha256'] == sha(PARENT / 'results/study.json'), 'lineage pins')
    demand(report['limits'] == protocol['limits'] and report['classification'] == 'Shared model coordinates under conditional printing boxes,not physical calibration', 'physical/quantifier promotion')
    rows, points = sources(inp)
    demand(report['rows'] == pack(rows) == parent['rows'] and report['points'] == pack(points) and len(rows) == len(points) == 106, 'independent source representation')
    expected = [(p, s, c) for p in inp['pairs'] for s in inp['shape_families'] for c in inp['cohorts']]
    demand(len(report['families']) == len(expected) == 18, 'joint family denominator')
    obs = {p['id']: p for p in points}; old = {f['id']: f for f in parent['families']}
    original_checks = lower_links = order_count = 0; queries = []
    for family, (pair, shape, cohort) in zip(report['families'], expected, strict=True):
        demand(set(family) == {'id', 'propeller', 'shape', 'cohort', 'observation_ids', 'order_count', 'queries'}, 'family keys')
        demand((family['id'], family['propeller'], family['shape'], family['cohort']) == (':'.join([pair['id'], shape, cohort]), pair['id'], shape, cohort), 'family identity/order')
        parents = [old[':'.join([pair['id'], key, shape, cohort])] for key in CHANNELS]
        ids = [[x.rsplit(':', 1)[0] for x in f['observation_ids']] for f in parents]
        demand(ids[0] == ids[1] == family['observation_ids'], 'same-row channel joins')
        pts = [obs[k] for k in ids[0]]; expected_orders = all_orders(pts, inp['maximum_orders_per_family'])
        demand(type(family['order_count']) is int and family['order_count'] == len(expected_orders), 'order count')
        demand(len(family['queries']) == len(inp['slope_caps']), 'cap denominator')
        for index, (q, word) in enumerate(zip(family['queries'], inp['slope_caps'], strict=True)):
            demand(set(q) == {'L', 'independent_best', 'shared_best', 'fixed_center', 'coupling_penalty', 'worst', 'best_order_index', 'order_certificates', 'budget_decisions'}, 'query keys')
            cap = Q(word); demand(Q(q['L']) == cap, 'cap identity')
            certs = q['order_certificates']
            demand(isinstance(certs, list) and len(certs) == len(expected_orders) and {tuple(c['order']) for c in certs} == expected_orders, 'all shared order alternatives')
            for c in certs:
                n, m = certificate(c, pts, shape, cap); original_checks += n; lower_links += m; order_count += 1
            demand(type(q['best_order_index']) is int and 0 <= q['best_order_index'] < len(certs), 'chosen common order')
            best = min(Q(c['epsilon']) for c in certs)
            demand(best == Q(q['shared_best']) == Q(certs[q['best_order_index']]['epsilon']), 'joint minimum over all orders')
            independent = max(Q(p['queries'][index]['best_epsilon']) for p in parents)
            center, upper = pair_extrema(pts, shape, cap)
            demand(independent == Q(q['independent_best']) and center == Q(q['fixed_center']) and Q(q['coupling_penalty']) == best-independent and independent <= best <= center <= upper, 'baseline/penalty ordering')
            demand(center == max(Q(p['queries'][index]['fixed_center_epsilon']) for p in parents) and upper == max(Q(p['queries'][index]['worst_epsilon']) for p in parents), 'parent max commutation readback')
            worst = q['worst']; demand(set(worst) == {'epsilon', 'channel', 'witness', 'coordinates', 'values'} and Q(worst['epsilon']) == upper, 'joint robust upper bound')
            original_checks += primal(pts, shape, cap, upper, worst['coordinates'], worst['values'])
            if upper == 0:
                demand(worst['channel'] is None and worst['witness'] is None, 'zero worst lower certificate')
            else:
                witness = worst['witness']; key = worst['channel']
                demand(key in CHANNELS and isinstance(witness, list) and len(witness) == 2 and all(x in ids[0] for x in witness), 'attained joint worst identity')
                a, b = [ids[0].index(x) for x in witness]; xs = list(map(Q, worst['coordinates']))
                demand((pts[a]['channels'][key][0]-pts[b]['channels'][key][1]-cap*cost(xs[a], xs[b], shape))/2 == upper, 'attained joint worst lower certificate')
            demand(len(q['budget_decisions']) == len(inp['extra_absolute_coefficient_budgets']), 'joint budget denominator')
            for d, budget in zip(q['budget_decisions'], inp['extra_absolute_coefficient_budgets'], strict=True):
                budget = Q(budget); state = 'IMPOSSIBLE_FOR_ALL_COORDINATES' if budget < best else 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR' if budget >= upper else 'COORDINATE_DEPENDENT'
                demand(set(d) == {'epsilon', 'status', 'independent_channels_compatible', 'fixed_centers_compatible'} and Q(d['epsilon']) == budget and d['status'] == state and d['independent_channels_compatible'] is (independent <= budget) and d['fixed_centers_compatible'] is (center <= budget), 'joint budget quantifiers')
            queries.append(q)
    fixture = load(HERE / 'counterexample.json'); examples = report['authored_counterexamples']
    demand(len(examples) == len(fixture['shape_families']) == 2, 'authored counterexample denominator')
    toy = [{**p, **{k: Q(p[k]) for k in ['x', 'a', 'b']}, 'channels': {k: list(map(Q, v)) for k, v in p['channels'].items()}} for p in fixture['points']]
    for example, shape in zip(examples, fixture['shape_families'], strict=True):
        demand(set(example) == {'tier', 'shape', 'L', 'independent_best', 'independent_zero_allowance_witnesses', 'order_certificate'} and example['tier'] == fixture['tier'] and example['shape'] == shape and Q(example['L']) == Q(fixture['L']) and Q(example['independent_best']) == 0, 'authored example identity')
        demand(example['independent_zero_allowance_witnesses'] == fixture['independent_zero_allowance_witnesses'], 'independent toy witnesses')
        for key in CHANNELS:
            w = example['independent_zero_allowance_witnesses'][key]
            original_checks += primal(toy, shape, Q(fixture['L']), Q(0), w['coordinates'], {key: w['values']}, channels=[key])
        n, m = certificate(example['order_certificate'], toy, shape, Q(fixture['L'])); original_checks += n; lower_links += m
        demand(Q(example['order_certificate']['epsilon']) == Q(1, 4), 'shared toy positive penalty')
    dispositions = {key: sum(d['status'] == key for q in queries for d in q['budget_decisions']) for key in
                    ['IMPOSSIBLE_FOR_ALL_COORDINATES', 'COORDINATE_DEPENDENT', 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR']}
    summary = {'source_files': 6, 'source_rows': 106, 'coefficient_observations': 212, 'families': 18, 'slope_queries': len(queries),
        'order_certificates': order_count, 'budget_decisions': sum(len(q['budget_decisions']) for q in queries),
        'strict_shared_coordinate_penalties': sum(Q(q['coupling_penalty']) > 0 for q in queries),
        'newly_impossible_budget_views': sum(d['independent_channels_compatible'] and d['status'] == 'IMPOSSIBLE_FOR_ALL_COORDINATES' for q in queries for d in q['budget_decisions']),
        'dispositions': dispositions, 'authored_counterexamples': len(examples)}
    demand(report['summary'] == summary, 'complete shared summary')
    return {'status': 'PASS', 'version': VERSION, 'freeze_sha256': pin, 'study_sha256': study_pin, 'summary': summary,
        'original_shared_coordinate_interval_pair_checks': original_checks, 'lower_certificate_links_checked': lower_links,
        'source_order_optima_checked': order_count, 'authored_examples_checked': 2, 'independent_source_parser_and_topological_orders': True,
        'primary_DP_or_primal_builder_imported': False, 'parent_scalar_optimum_proofs_reused': True,
        'shared_interval_extension_theory_and_rationals': True, 'formal_proof_checker': False, 'limits': protocol['limits']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256'); parser.add_argument('--candidate'); args = parser.parse_args()
    target = HERE / 'results/study.json'; demand(sha(target) == args.study_sha256, 'external study pin')
    try:
        result = verify(load(args.candidate or target), args.freeze_sha256, args.study_sha256)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        print(encoded({'status': 'REFUSED', 'errors': [{'code': 'shared_coordinate_refused', 'message': str(exc)}]}).decode(), end='')
        raise SystemExit(2)
    if args.candidate:
        raise ValueError('candidate unexpectedly admitted')
    output = HERE / 'results/audit.json'
    if args.action == 'capture':
        write(output, result)
    else:
        demand(args.audit_sha256 and sha(output) == args.audit_sha256 and output.read_bytes() == encoded(result), 'exact independent replay')
    print({'status': 'PASS', 'audit_sha256': sha(output), 'original_checks': result['original_shared_coordinate_interval_pair_checks'], 'lower_links': result['lower_certificate_links_checked']})
