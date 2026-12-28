"""Simultaneous CT/CP printing-box compatibility at inherited diagnostics."""
import argparse
from fractions import Fraction as Q
from model import optimize_order, orders, parse, worst
from record import HERE, PARENT, RAW, VERSION, checked, encoded, load, pack, sha, write


def disposition(budget, best, upper):
    return 'IMPOSSIBLE_FOR_ALL_COORDINATES' if budget < best else 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR' if budget >= upper else 'COORDINATE_DEPENDENT'


def produce(pin):
    protocol = checked(pin); inp = load(HERE / 'inputs.json'); parent = load(PARENT / 'results/study.json')
    parent_map = {f['id']: f for f in parent['families']}; rows, points = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            a, b = parse((RAW / (run+'.txt')).read_bytes(), run, pair['id'])
            rows.extend(a); points.extend(b)
    if rows != parent['rows'] or len(rows) != 106 or len(points) != 106:
        raise ValueError('complete source rows')
    families = []
    for pair in inp['pairs']:
        for shape in inp['shape_families']:
            for cohort in inp['cohorts']:
                old = [parent_map[':'.join([pair['id'], k, shape, cohort])] for k in inp['channels']]
                ids = [[name.rsplit(':', 1)[0] for name in f['observation_ids']] for f in old]
                if ids[0] != ids[1]:
                    raise ValueError('paired channel row identity')
                by_id = {p['id']: p for p in points}; pts = [by_id[name] for name in ids[0]]
                permutations = orders(pts, inp['maximum_orders_per_family']); queries = []
                for index, cap in enumerate(map(Q, inp['slope_caps'])):
                    certificates = [optimize_order(order, shape, cap) for order in permutations]
                    chosen = min(range(len(certificates)), key=lambda k: certificates[k]['epsilon']); best = certificates[chosen]['epsilon']
                    independent = max(Q(f['queries'][index]['best_epsilon']) for f in old)
                    center = max(Q(f['queries'][index]['fixed_center_epsilon']) for f in old)
                    upper = worst(pts, shape, cap)
                    if not independent <= best <= center <= upper['epsilon'] or upper['epsilon'] != max(Q(f['queries'][index]['worst_epsilon']) for f in old):
                        raise ValueError('shared versus independent or worst baseline')
                    decisions = [{'epsilon': e, 'status': disposition(e, best, upper['epsilon']),
                                  'independent_channels_compatible': independent <= e, 'fixed_centers_compatible': center <= e}
                                 for e in map(Q, inp['extra_absolute_coefficient_budgets'])]
                    queries.append({'L': cap, 'independent_best': independent, 'shared_best': best, 'fixed_center': center,
                        'coupling_penalty': best-independent, 'worst': upper, 'best_order_index': chosen,
                        'order_certificates': certificates, 'budget_decisions': decisions})
                families.append({'id': ':'.join([pair['id'], shape, cohort]), 'propeller': pair['id'], 'shape': shape,
                    'cohort': cohort, 'observation_ids': ids[0], 'order_count': len(permutations), 'queries': queries})
    fixture = load(HERE / 'counterexample.json')
    toy = [{**p, **{k: Q(p[k]) for k in ['x', 'a', 'b']}, 'channels': {k: list(map(Q, v)) for k, v in p['channels'].items()}} for p in fixture['points']]
    examples = [{'tier': fixture['tier'], 'shape': shape, 'L': Q(fixture['L']), 'independent_best': Q(0),
                 'independent_zero_allowance_witnesses': fixture['independent_zero_allowance_witnesses'],
                 'order_certificate': optimize_order(toy, shape, Q(fixture['L']))} for shape in fixture['shape_families']]
    qs = [q for f in families for q in f['queries']]
    counts = {key: sum(d['status'] == key for q in qs for d in q['budget_decisions']) for key in
              ['IMPOSSIBLE_FOR_ALL_COORDINATES', 'COORDINATE_DEPENDENT', 'COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR']}
    summary = {'source_files': 6, 'source_rows': 106, 'coefficient_observations': 212, 'families': len(families), 'slope_queries': len(qs),
        'order_certificates': sum(len(q['order_certificates']) for q in qs), 'budget_decisions': sum(len(q['budget_decisions']) for q in qs),
        'strict_shared_coordinate_penalties': sum(q['coupling_penalty'] > 0 for q in qs),
        'newly_impossible_budget_views': sum(d['independent_channels_compatible'] and d['status'] == 'IMPOSSIBLE_FOR_ALL_COORDINATES' for q in qs for d in q['budget_decisions']),
        'dispositions': counts, 'authored_counterexamples': len(examples)}
    return pack({'version': VERSION, 'freeze_sha256': pin, 'inputs_sha256': sha(HERE / 'inputs.json'), 'parent_study_sha256': sha(PARENT / 'results/study.json'),
        'classification': 'Shared model coordinates under conditional printing boxes,not physical calibration', 'rows': rows, 'points': points,
        'families': families, 'authored_counterexamples': examples, 'summary': summary, 'limits': protocol['limits']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    result = produce(args.freeze_sha256); target = HERE / 'results/study.json'
    if args.action == 'capture':
        write(target, result)
    elif not args.study_sha256 or sha(target) != args.study_sha256 or target.read_bytes() != encoded(result):
        raise ValueError('exact shared study replay')
    print({'status': 'PASS', 'study_sha256': sha(target), 'summary': result['summary']})
