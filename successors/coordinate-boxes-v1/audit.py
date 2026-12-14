"""Independent source parsing, order coverage and original-coordinate certificates.

No primary graph builder, optimizer, Bellman-Ford, model or study is imported.
The octagonal transform, source records and rational arithmetic are shared.
"""
import argparse
from decimal import Decimal
from fractions import Fraction as Q
import re
from record import HERE, PARENT, RAW, VERSION, checked, encoded, load, pack, sha, write


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def sources(inp):
    rows, points = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            data = (RAW / (run+'.txt')).read_bytes()
            demand(0 < len(data) <= 65536 and all(c < 128 for c in data), 'audit source size/ASCII')
            lines = data.decode('ascii').splitlines()
            demand(re.findall(r'\S+', lines[0]) == ['J', 'CT', 'CP', 'eta'], 'audit source header')
            previous = None; trailing = False; count = 0
            for number, text in enumerate(lines[1:], 2):
                if not text.strip():
                    trailing = True; continue
                words = re.findall(r'\S+', text)
                demand(not trailing and len(words) == 4 and all(re.fullmatch(r'[+-]?(0|[1-9]\d*)\.\d+', w) for w in words), 'audit decimal row')
                vals = [Q(Decimal(w)) for w in words]
                x = vals[0]; demand(x >= 0 and (previous is None or x > previous), 'audit source coordinate order')
                previous = x; count += 1; half = Q(1, 2*10**(-Decimal(words[0]).as_tuple().exponent))
                rows.append({'run': run, 'line': number, 'lexemes': words})
                for col, channel in [(1, 'CT'), (2, 'CP')]:
                    h = Q(1, 2*10**(-Decimal(words[col]).as_tuple().exponent))
                    points.append({'id': run+':'+str(number)+':'+channel, 'run': run, 'propeller': pair['id'], 'channel': channel,
                        'x': x, 'a': x-half, 'b': x+half, 'lower': vals[col]-h, 'upper': vals[col]+h})
            demand(2 <= count <= 512, 'audit source rows')
    return rows, points


def all_orders(points, cap):
    """Topological orders of forced nonoverlap precedences, unlike group products."""
    by_id = {p['id']: p for p in points}
    for i in points:
        for j in points:
            if i['x'] == j['x']:
                demand((i['a'], i['b']) == (j['a'], j['b']), 'equal-center box identity')
            elif i['x'] < j['x']:
                demand(i['b'] <= j['a'], 'partial overlap scope')
    predecessors = {p['id']: {q['id'] for q in points if q['x'] < p['x'] and q['b'] <= p['a']} for p in points}
    result = []
    def visit(prefix, remaining):
        if not remaining:
            result.append(tuple(prefix)); demand(len(result) <= cap, 'audit order cap'); return
        for name in sorted(remaining):
            if not predecessors[name].intersection(remaining):
                visit(prefix+[name], remaining-{name})
    visit([], set(by_id))
    return set(result)


def separation(x, y, shape):
    return abs(y-x) if shape == 'LIPSCHITZ' else max(Q(0), y-x)


def original_primal(points, shape, cap, epsilon, xs, ys, ordered=False):
    demand(isinstance(xs, list) and isinstance(ys, list) and len(xs) == len(ys) == len(points), 'coordinate/value denominator')
    xs, ys = list(map(Q, xs)), list(map(Q, ys))
    for p, x, y in zip(points, xs, ys, strict=True):
        demand(p['a'] <= x <= p['b'] and p['lower']-epsilon <= y <= p['upper']+epsilon, 'original coordinate/value box')
    if ordered:
        demand(all(x <= y for x, y in zip(xs, xs[1:])), 'ordered original coordinates')
    for i in range(len(points)):
        for j in range(len(points)):
            demand(ys[i]-ys[j] <= cap*separation(xs[i], xs[j], shape), 'original slope/shape pair')
    return len(points)**2+2*len(points)


def allowed_edges(points, shape, cap):
    """Independently expand source inequalities into symbolic coherent edges."""
    inequalities = []
    def label(kind, p, sign):
        return kind+':'+p['id']+':'+('+' if sign == 1 else '-')
    for index, p in enumerate(points):
        factor = 2 if shape == 'LIPSCHITZ' else 1
        inequalities += [([('U', p, 1), ('V', p, 1)], factor*cap*p['b'], 0),
                         ([('U', p, -1), ('V', p, -1)], -factor*cap*p['a'], 0)]
        if shape == 'LIPSCHITZ':
            inequalities += [([('U', p, 1), ('V', p, -1)], 2*p['upper'], 2),
                             ([('U', p, -1), ('V', p, 1)], -2*p['lower'], 2)]
        else:
            inequalities += [([('V', p, 1)], -p['lower'], 1), ([('V', p, -1)], p['upper'], 1)]
        if index:
            for kind in ['U', 'V']:
                inequalities.append(([(kind, points[index-1], 1), (kind, p, -1)], Q(0), 0))
    edges = set()
    for terms, a, b in inequalities:
        if len(terms) == 1:
            kind, p, sign = terms[0]
            edges.add((label(kind, p, -sign), label(kind, p, sign), 2*a, 2*b))
        else:
            first, second = terms
            for left, right in [(first, second), (second, first)]:
                edges.add((label(right[0], right[1], -right[2]), label(left[0], left[1], left[2]), Q(a), b))
    return edges


def order_certificate(cert, points, shape, cap, update_cap):
    demand(set(cert) == {'order', 'epsilon', 'coordinates', 'values', 'dual_cycle', 'zero_cap_witness', 'cycle_updates'}, 'order certificate keys')
    point_map = {p['id']: p for p in points}
    demand(len(cert['order']) == len(points) and set(cert['order']) == set(point_map), 'complete order identity')
    pts = [point_map[k] for k in cert['order']]; epsilon = Q(cert['epsilon'])
    demand(epsilon >= 0 and type(cert['cycle_updates']) is int and 0 <= cert['cycle_updates'] <= update_cap, 'nonnegative optimum/update budget')
    checks = original_primal(pts, shape, cap, epsilon, cert['coordinates'], cert['values'], ordered=True)
    if cap == 0:
        demand(cert['dual_cycle'] is None and cert['cycle_updates'] == 0, 'zero-cap graph not required')
        if epsilon == 0:
            demand(cert['zero_cap_witness'] is None, 'zero optimum certificate')
        else:
            witness = cert['zero_cap_witness']; demand(isinstance(witness, list) and len(witness) == 2 and all(k in point_map for k in witness), 'zero-cap witness')
            i, j = [point_map[k] for k in witness]
            demand((i['lower']-j['upper'])/2 == epsilon, 'constant-function lower certificate')
        return checks, 0
    demand(cert['zero_cap_witness'] is None, 'positive-cap witness type')
    if epsilon == 0:
        demand(cert['dual_cycle'] is None and cert['cycle_updates'] == 0, 'zero optimum uses nonnegativity')
        return checks, 0
    demand(cert['cycle_updates'] > 0 and isinstance(cert['dual_cycle'], list) and cert['dual_cycle'], 'active positive optimum cycle')
    allowed = allowed_edges(pts, shape, cap); cycle = cert['dual_cycle']
    a = Q(0); b = 0
    for k, edge in enumerate(cycle):
        demand(isinstance(edge, list) and len(edge) == 4 and type(edge[3]) is int and edge[3] >= 0, 'symbolic cycle edge encoding')
        source, target, constant, slope = edge
        demand((source, target, Q(constant), slope) in allowed and target == cycle[(k+1)%len(cycle)][0], 'allowed closed source cycle')
        a += Q(constant); b += slope
    demand(b > 0 and a < 0 and a+b*epsilon == 0, 'tight cycle lower bound')
    return checks, len(cycle)


def extrema(points, shape, cap):
    low, fixed, high = Q(0), Q(0), Q(0)
    for i in points:
        for j in points:
            if shape == 'LIPSCHITZ':
                far = max(abs(j['b']-i['a']), abs(i['b']-j['a']))
                near = max(Q(0), j['a']-i['b'], i['a']-j['b'])
            else:
                far, near = max(Q(0), j['b']-i['a']), max(Q(0), j['a']-i['b'])
            gap = i['lower']-j['upper']
            low = max(low, (gap-cap*far)/2)
            fixed = max(fixed, (gap-cap*separation(i['x'], j['x'], shape))/2)
            high = max(high, (gap-cap*near)/2)
    return low, fixed, high


def verify(report, pin, study_pin):
    protocol = checked(pin); inp = load(HERE / 'inputs.json'); parent = load(PARENT / 'results/study.json')
    demand(set(report) == {'version', 'freeze_sha256', 'inputs_sha256', 'parent_study_sha256', 'classification', 'rows', 'observations', 'families', 'authored_counterexample', 'summary', 'limits'}, 'report keys')
    demand(report['version'] == VERSION and report['freeze_sha256'] == pin and report['inputs_sha256'] == sha(HERE / 'inputs.json') and report['parent_study_sha256'] == sha(PARENT / 'results/study.json'), 'external lineage pins')
    demand(report['limits'] == protocol['limits'] and report['classification'] == 'Conditional independent printing-box geometry, not physical metrology', 'quantifier/evidence promotion')
    rows, observations = sources(inp)
    demand(report['rows'] == pack(rows) == parent['rows'] and report['observations'] == pack(observations), 'independent source representation')
    demand(len(rows) == 106 and len(observations) == 212 and len(report['families']) == len(parent['families']) == 36, 'complete source/family denominators')
    obs = {p['id']: p for p in observations}; queries = []; original_checks = cycle_edges = order_count = 0
    for family, pf in zip(report['families'], parent['families'], strict=True):
        demand(set(family) == {'id', 'propeller', 'channel', 'shape', 'cohort', 'observation_ids', 'order_count', 'queries'}, 'family keys')
        demand(all(family[k] == pf[k] for k in ['id', 'propeller', 'channel', 'shape', 'cohort', 'observation_ids']), 'inherited family identity/order')
        points = [obs[k] for k in family['observation_ids']]; shape = family['shape']
        expected_orders = all_orders(points, inp['maximum_orders_per_family'])
        demand(type(family['order_count']) is int and family['order_count'] == len(expected_orders), 'order denominator')
        demand(len(family['queries']) == len(inp['slope_caps']), 'slope query denominator')
        for q, word, pq in zip(family['queries'], inp['slope_caps'], pf['samples'], strict=True):
            demand(set(q) == {'L', 'pairwise_optimistic_lower', 'best_epsilon', 'fixed_center_epsilon', 'worst_epsilon', 'best_order_index', 'order_certificates', 'worst_witness', 'worst_coordinates', 'worst_values', 'budget_decisions'}, 'query keys')
            cap = Q(word); demand(Q(q['L']) == cap, 'slope card identity')
            certs = q['order_certificates']
            demand(isinstance(certs, list) and len(certs) == len(expected_orders) and {tuple(c['order']) for c in certs} == expected_orders, 'all order alternatives retained')
            for cert in certs:
                n, m = order_certificate(cert, points, shape, cap, inp['maximum_cycle_updates_per_order'])
                original_checks += n; cycle_edges += m; order_count += 1
            demand(type(q['best_order_index']) is int and 0 <= q['best_order_index'] < len(certs), 'best order index')
            best = min(Q(c['epsilon']) for c in certs)
            low, fixed, worst = extrema(points, shape, cap)
            demand(best == Q(q['best_epsilon']) == Q(certs[q['best_order_index']]['epsilon']), 'joint global minimum across orders')
            demand((low, fixed, worst) == tuple(map(Q, [q['pairwise_optimistic_lower'], q['fixed_center_epsilon'], q['worst_epsilon']])) and fixed == Q(pq['epsilon']), 'pair extrema/parent center readback')
            demand(0 <= low <= best <= fixed <= worst, 'quantifier ordering')
            original_checks += original_primal(points, shape, cap, worst, q['worst_coordinates'], q['worst_values'])
            witness = q['worst_witness']
            if worst == 0:
                demand(witness is None, 'zero worst witness')
            else:
                demand(isinstance(witness, list) and len(witness) == 2 and all(k in obs and k in family['observation_ids'] for k in witness), 'worst witness identity')
                i, j = [family['observation_ids'].index(k) for k in witness]
                xs = list(map(Q, q['worst_coordinates']))
                demand((points[i]['lower']-points[j]['upper']-cap*separation(xs[i], xs[j], shape))/2 == worst, 'attained worst lower pair')
            demand(len(q['budget_decisions']) == len(inp['extra_absolute_coefficient_budgets']), 'budget views denominator')
            for d, budget in zip(q['budget_decisions'], inp['extra_absolute_coefficient_budgets'], strict=True):
                budget = Q(budget)
                state = 'IMPOSSIBLE_FOR_ALL_COORDINATES' if budget < best else 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR' if budget >= worst else 'COORDINATE_DEPENDENT'
                demand(set(d) == {'epsilon', 'status', 'parent_fixed_compatible'} and Q(d['epsilon']) == budget and d['status'] == state and d['parent_fixed_compatible'] is (fixed <= budget), 'budget quantifier classification')
            queries.append(q)
    fixture = load(HERE / 'counterexample.json'); counter = report['authored_counterexample']
    demand(set(counter) == {'tier', 'shape', 'L', 'pairwise_optimistic_lower', 'order_certificate'} and counter['tier'] == fixture['tier'] and counter['shape'] == fixture['shape'] and Q(counter['L']) == Q(fixture['L']), 'authored counterexample identity')
    toy = [{k: Q(v) if k != 'id' else v for k, v in p.items()} for p in fixture['points']]
    n, m = order_certificate(counter['order_certificate'], toy, fixture['shape'], Q(fixture['L']), inp['maximum_cycle_updates_per_order'])
    demand(extrema(toy, fixture['shape'], Q(fixture['L']))[0] == Q(counter['pairwise_optimistic_lower']) == 0 and Q(counter['order_certificate']['epsilon']) == Q(1, 4), 'joint-versus-pairwise counterexample')
    original_checks += n; cycle_edges += m
    dispositions = {kind: sum(d['status'] == kind for q in queries for d in q['budget_decisions']) for kind in
                    ['IMPOSSIBLE_FOR_ALL_COORDINATES', 'COORDINATE_DEPENDENT', 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR']}
    summary = {'source_files': 6, 'source_rows': 106, 'coefficient_observations': 212, 'families': 36, 'slope_queries': len(queries),
        'order_certificates': order_count, 'strict_coordinate_benefits': sum(Q(q['best_epsilon']) < Q(q['fixed_center_epsilon']) for q in queries),
        'strict_worst_increases': sum(Q(q['worst_epsilon']) > Q(q['fixed_center_epsilon']) for q in queries),
        'strict_joint_over_pairwise_gaps': sum(Q(q['best_epsilon']) > Q(q['pairwise_optimistic_lower']) for q in queries),
        'budget_decisions': sum(len(q['budget_decisions']) for q in queries), 'dispositions': dispositions,
        'maximum_cycle_updates': max(c['cycle_updates'] for q in queries for c in q['order_certificates'])}
    demand(report['summary'] == summary, 'complete summary')
    return {'status': 'PASS', 'version': VERSION, 'freeze_sha256': pin, 'study_sha256': study_pin, 'summary': summary,
        'original_coordinate_interval_and_pair_checks': original_checks, 'allowed_closed_cycle_edges_checked': cycle_edges,
        'source_order_optima_checked': order_count, 'authored_counterexamples_checked': 1, 'independent_source_parser_and_topological_orders': True,
        'primary_graph_builder_or_optimizer_imported': False, 'shared_octagonal_transform_and_rationals': True,
        'formal_proof_checker': False, 'limits': protocol['limits']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256'); parser.add_argument('--candidate'); args = parser.parse_args()
    target = HERE / 'results/study.json'; demand(sha(target) == args.study_sha256, 'external study pin')
    try:
        result = verify(load(args.candidate or target), args.freeze_sha256, args.study_sha256)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        print(encoded({'status': 'REFUSED', 'errors': [{'code': 'coordinate_box_refused', 'message': str(exc)}]}).decode(), end='')
        raise SystemExit(2)
    if args.candidate:
        raise ValueError('candidate unexpectedly admitted')
    output = HERE / 'results/audit.json'
    if args.action == 'capture':
        write(output, result)
    else:
        demand(args.audit_sha256 and sha(output) == args.audit_sha256 and output.read_bytes() == encoded(result), 'exact independent replay')
    print({'status': 'PASS', 'audit_sha256': sha(output), 'original_checks': result['original_coordinate_interval_and_pair_checks'], 'cycle_edges': result['allowed_closed_cycle_edges_checked']})
