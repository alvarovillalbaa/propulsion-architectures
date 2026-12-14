"""Full source-exposed regularity tradeoffs and within/pooled controls."""
import argparse
from fractions import Fraction as Q
from model import constraints, hull, minimum_slope, optimum, parse, primal
from record import HERE, PARENT, VERSION, checked, encoded, load, pack, sha, write


def produce(pin):
    protocol = checked(pin); inp = load(HERE / 'inputs.json')
    rows, observations = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            a, b = parse((PARENT / 'raw' / (run+'.txt')).read_bytes(), run, pair['id'])
            rows.extend(a); observations.extend(b)
    if len(rows) != 106 or len(observations) != 212:
        raise ValueError('complete inherited source denominator')
    families = []
    for pair in inp['pairs']:
        for channel in inp['channels']:
            for shape in inp['shape_families']:
                for cohort in inp['cohorts']:
                    runs = pair['runs'] if cohort == 'POOLED' else [pair['runs'][0 if cohort == 'LOW' else 1]]
                    pts = sorted([p for p in observations if p['run'] in runs and p['channel'] == channel], key=lambda p: (p['x'], p['id']))
                    lines = constraints(pts, shape)
                    samples = []
                    for cap in map(Q, inp['slope_caps']):
                        epsilon, witness = optimum(lines, cap)
                        samples.append({'L': cap, 'epsilon': epsilon, 'witness': witness, 'values': primal(pts, shape, cap, epsilon)})
                    budgets = []
                    for epsilon in map(Q, inp['extra_absolute_coefficient_budgets']):
                        item = minimum_slope(lines, epsilon)
                        if item['minimum_L'] is not None:
                            item['values'] = primal(pts, shape, item['minimum_L'], epsilon)
                        budgets.append(item)
                    families.append({'id': ':'.join([pair['id'], channel, shape, cohort]), 'propeller': pair['id'],
                        'channel': channel, 'shape': shape, 'cohort': cohort, 'observation_ids': [p['id'] for p in pts],
                        'curve': hull(lines), 'samples': samples, 'budgets': budgets})
    comparisons = []
    for pair in inp['pairs']:
        for channel in inp['channels']:
            for shape in inp['shape_families']:
                group = {f['cohort']: f for f in families if (f['propeller'], f['channel'], f['shape']) == (pair['id'], channel, shape)}
                for k, cap in enumerate(map(Q, inp['slope_caps'])):
                    low, high, pool = [group[c]['samples'][k]['epsilon'] for c in ['LOW', 'HIGH', 'POOLED']]
                    comparisons.append({'propeller': pair['id'], 'channel': channel, 'shape': shape, 'L': cap,
                        'single_run_floor': max(low, high), 'pooled_epsilon': pool, 'pooling_extra': pool-max(low, high)})
    summary = {'source_files': 6, 'source_rows': len(rows), 'coefficient_observations': len(observations), 'families': len(families),
        'hull_segments': sum(len(f['curve']) for f in families), 'slope_cap_queries': sum(len(f['samples']) for f in families),
        'error_budget_queries': sum(len(f['budgets']) for f in families),
        'impossible_budget_queries': sum(b['status'] == 'IMPOSSIBLE_FOR_ANY_L' for f in families for b in f['budgets']),
        'pooling_comparisons': len(comparisons), 'strict_pooling_extra_at_declared_caps': sum(c['pooling_extra'] > 0 for c in comparisons)}
    return pack({'version': VERSION, 'freeze_sha256': pin, 'inputs_sha256': sha(HERE / 'inputs.json'),
        'classification': 'Conditional regularity compatibility of exposed printed source representations',
        'rows': rows, 'observations': observations, 'families': families, 'pooling_comparisons': comparisons,
        'summary': summary, 'limits': protocol['limits']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    report = produce(args.freeze_sha256); target = HERE / 'results/study.json'
    if args.action == 'capture':
        write(target, report)
    elif not args.study_sha256 or sha(target) != args.study_sha256 or target.read_bytes() != encoded(report):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'study_sha256': sha(target), 'summary': report['summary']})
