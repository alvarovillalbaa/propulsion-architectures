"""Existential and robust coordinate-box extrema at inherited slope caps."""
import argparse
from fractions import Fraction as Q
from model import optimize_order, orders, pair_optimum, parse, worst_witness
from record import HERE, PARENT, RAW, VERSION, checked, encoded, load, pack, sha, write


def decision(budget, best, worst):
    return 'IMPOSSIBLE_FOR_ALL_COORDINATES' if budget < best else 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR' if budget >= worst else 'COORDINATE_DEPENDENT'


def produce(pin):
    protocol = checked(pin); inp = load(HERE / 'inputs.json')
    previous = load(PARENT / 'results/study.json')
    parent_families = {f['id']: f for f in previous['families']}
    rows, observations = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            a, b = parse((RAW / (run+'.txt')).read_bytes(), run, pair['id'])
            rows.extend(a); observations.extend(b)
    if len(rows) != 106 or len(observations) != 212 or rows != previous['rows']:
        raise ValueError('complete inherited source rows')
    families = []
    for pair in inp['pairs']:
        for channel in inp['channels']:
            for shape in inp['shape_families']:
                for cohort in inp['cohorts']:
                    fid = ':'.join([pair['id'], channel, shape, cohort]); parent = parent_families[fid]
                    point_map = {p['id']: p for p in observations}
                    points = [point_map[k] for k in parent['observation_ids']]
                    permutations = orders(points, inp['maximum_orders_per_family'])
                    queries = []
                    for k, cap in enumerate(map(Q, inp['slope_caps'])):
                        certificates = [optimize_order(order, shape, cap, inp['maximum_cycle_updates_per_order']) for order in permutations]
                        best_index = min(range(len(certificates)), key=lambda z: certificates[z]['epsilon'])
                        best = certificates[best_index]['epsilon']
                        worst, witness, xs, ys = worst_witness(points, shape, cap)
                        fixed, _ = pair_optimum(points, shape, cap)
                        optimistic, _ = pair_optimum(points, shape, cap, 'optimistic')
                        if not 0 <= optimistic <= best <= fixed <= worst or fixed != Q(parent['samples'][k]['epsilon']):
                            raise ValueError('quantifier bounds or fixed parent readback')
                        decisions = [{'epsilon': e, 'status': decision(e, best, worst), 'parent_fixed_compatible': fixed <= e}
                                     for e in map(Q, inp['extra_absolute_coefficient_budgets'])]
                        queries.append({'L': cap, 'pairwise_optimistic_lower': optimistic, 'best_epsilon': best, 'fixed_center_epsilon': fixed,
                            'worst_epsilon': worst, 'best_order_index': best_index, 'order_certificates': certificates,
                            'worst_witness': witness, 'worst_coordinates': xs, 'worst_values': ys, 'budget_decisions': decisions})
                    families.append({'id': fid, 'propeller': pair['id'], 'channel': channel, 'shape': shape, 'cohort': cohort,
                                     'observation_ids': parent['observation_ids'], 'order_count': len(permutations), 'queries': queries})
    source = load(HERE / 'counterexample.json')
    toy = [{k: Q(v) if k != 'id' else v for k, v in p.items()} for p in source['points']]
    counterexample = {'tier': source['tier'], 'shape': source['shape'], 'L': Q(source['L']),
        'pairwise_optimistic_lower': pair_optimum(toy, source['shape'], Q(source['L']), 'optimistic')[0],
        'order_certificate': optimize_order(toy, source['shape'], Q(source['L']))}
    queries = [q for f in families for q in f['queries']]
    dispositions = {kind: sum(d['status'] == kind for q in queries for d in q['budget_decisions']) for kind in
                    ['IMPOSSIBLE_FOR_ALL_COORDINATES', 'COORDINATE_DEPENDENT', 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR']}
    summary = {'source_files': 6, 'source_rows': len(rows), 'coefficient_observations': len(observations), 'families': len(families),
        'slope_queries': len(queries), 'order_certificates': sum(len(q['order_certificates']) for q in queries),
        'strict_coordinate_benefits': sum(q['best_epsilon'] < q['fixed_center_epsilon'] for q in queries),
        'strict_worst_increases': sum(q['worst_epsilon'] > q['fixed_center_epsilon'] for q in queries),
        'strict_joint_over_pairwise_gaps': sum(q['best_epsilon'] > q['pairwise_optimistic_lower'] for q in queries),
        'budget_decisions': sum(len(q['budget_decisions']) for q in queries), 'dispositions': dispositions,
        'maximum_cycle_updates': max(c['cycle_updates'] for q in queries for c in q['order_certificates'])}
    return pack({'version': VERSION, 'freeze_sha256': pin, 'inputs_sha256': sha(HERE / 'inputs.json'),
        'parent_study_sha256': sha(PARENT / 'results/study.json'), 'classification': 'Conditional independent printing-box geometry, not physical metrology',
        'rows': rows, 'observations': observations, 'families': families, 'authored_counterexample': counterexample,
        'summary': summary, 'limits': protocol['limits']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    result = produce(args.freeze_sha256); target = HERE / 'results/study.json'
    if args.action == 'capture':
        write(target, result)
    elif not args.study_sha256 or sha(target) != args.study_sha256 or target.read_bytes() != encoded(result):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'study_sha256': sha(target), 'summary': result['summary']})
