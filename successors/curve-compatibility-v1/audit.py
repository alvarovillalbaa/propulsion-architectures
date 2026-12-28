"""Independent source parser, segment certificates and path feasibility.

Imports no primary study/model code. Exact-rational arithmetic and the written
extension theorem are shared. This checks a finite mathematical representation,
not physical uncertainty, a Reynolds intervention or a formal proof checker.
"""
import argparse
from decimal import Decimal
from fractions import Fraction as Q
import re
from record import HERE, PARENT, VERSION, checked, encoded, load, pack, sha, write


def demand(ok, message):
    if not ok:
        raise ValueError(message)


def read_sources(inp):
    rows, points = [], []
    for pair in inp['pairs']:
        for run in pair['runs']:
            raw = (PARENT / 'raw' / (run+'.txt')).read_bytes()
            demand(len(raw) <= 65536 and all(x < 128 for x in raw), 'audit ASCII/size')
            texts = raw.decode('ascii').splitlines()
            demand(re.split(r'\s+', texts[0].strip()) == ['J', 'CT', 'CP', 'eta'], 'audit columns')
            previous = None; trailing = False; count = 0
            for line_no, text in enumerate(texts[1:], 2):
                if not text.strip():
                    trailing = True; continue
                demand(not trailing, 'audit internal blank')
                words = re.findall(r'\S+', text)
                demand(len(words) == 4 and all(re.fullmatch(r'[+-]?(0|[1-9]\d*)\.\d+', s) for s in words), 'audit fixed decimal')
                values = [Q(Decimal(s)) for s in words]
                x = values[0]
                demand(x >= 0 and (previous is None or x > previous), 'audit coordinate order')
                previous = x; count += 1
                rows.append({'run': run, 'line': line_no, 'lexemes': words})
                for index, channel in [(1, 'CT'), (2, 'CP')]:
                    digits = -Decimal(words[index]).as_tuple().exponent
                    half = Q(1, 2*10**digits)
                    points.append({'id': run+':'+str(line_no)+':'+channel, 'run': run, 'propeller': pair['id'], 'channel': channel,
                                   'x': x, 'lower': values[index]-half, 'upper': values[index]+half})
            demand(2 <= count <= 512, 'audit row count')
    return rows, points


def cost(x, y, shape):
    return abs(y-x) if shape == 'LIPSCHITZ' else max(Q(0), y-x)


def propagated(points, shape, cap, epsilon):
    """Forward reachable intervals and a separate backward feasible assignment."""
    ranges = []
    for index, p in enumerate(points):
        lo, hi = p['lower']-epsilon, p['upper']+epsilon
        if index:
            gap = cap*(p['x']-points[index-1]['x'])
            left, right = ranges[-1]
            lo = max(lo, left-gap)
            hi = min(hi, right+gap if shape == 'LIPSCHITZ' else right)
        if lo > hi:
            return None
        ranges.append((lo, hi))
    values = [None]*len(points); values[-1] = ranges[-1][0]
    for index in reversed(range(len(points)-1)):
        gap = cap*(points[index+1]['x']-points[index]['x'])
        lo, hi = ranges[index]; nxt = values[index+1]
        lo = max(lo, nxt-gap if shape == 'LIPSCHITZ' else nxt)
        hi = min(hi, nxt+gap)
        demand(lo <= hi, 'audit backward feasibility')
        values[index] = lo
    return values


def primal(points, shape, cap, epsilon, values):
    demand(isinstance(values, list) and len(values) == len(points), 'primal denominator')
    vals = list(map(Q, values))
    for p, v in zip(points, vals, strict=True):
        demand(p['lower']-epsilon <= v <= p['upper']+epsilon, 'source interval primal')
    for i, p in enumerate(points):
        for j, q in enumerate(points):
            # p at x_i is a lower anchor for q at x_j.
            demand(vals[i]-vals[j] <= cap*cost(p['x'], q['x'], shape), 'shape/slope primal')
    independent = propagated(points, shape, cap, epsilon)
    demand(independent is not None, 'independent path feasibility')
    return len(points)**2+len(points)


def witness_line(witness, point_map, shape):
    if witness is None:
        return Q(0), Q(0)
    demand(isinstance(witness, list) and len(witness) == 2 and all(x in point_map for x in witness), 'dual witness identity')
    a, b = [point_map[k] for k in witness]
    return (a['lower']-b['upper'])/2, -cost(a['x'], b['x'], shape)/2


def verify(report, pin, study_pin):
    p = checked(pin); inp = load(HERE / 'inputs.json')
    demand(set(report) == {'version', 'freeze_sha256', 'inputs_sha256', 'classification', 'rows', 'observations', 'families', 'pooling_comparisons', 'summary', 'limits'}, 'report keys')
    demand(report['version'] == VERSION and report['freeze_sha256'] == pin and report['inputs_sha256'] == sha(HERE / 'inputs.json'), 'report pins')
    demand(report['classification'] == 'Conditional regularity compatibility of exposed printed source representations' and report['limits'] == p['limits'], 'evidence class/physical promotion')
    rows, observations = read_sources(inp)
    demand(report['rows'] == pack(rows) and report['observations'] == pack(observations), 'independent source parse')
    demand(len(rows) == 106 and len(observations) == 212, 'source denominator')
    expected = [(pair, channel, shape, cohort) for pair in inp['pairs'] for channel in inp['channels'] for shape in inp['shape_families'] for cohort in inp['cohorts']]
    demand(len(report['families']) == len(expected) == 36, 'family denominator')
    pair_checks = primal_checks = propagated_primals = 0
    for family, (pair, channel, shape, cohort) in zip(report['families'], expected, strict=True):
        demand(set(family) == {'id', 'propeller', 'channel', 'shape', 'cohort', 'observation_ids', 'curve', 'samples', 'budgets'}, 'family keys')
        demand((family['id'], family['propeller'], family['channel'], family['shape'], family['cohort']) == (':'.join([pair['id'], channel, shape, cohort]), pair['id'], channel, shape, cohort), 'family identity/order')
        runs = pair['runs'] if cohort == 'POOLED' else [pair['runs'][0 if cohort == 'LOW' else 1]]
        pts = sorted([z for z in observations if z['run'] in runs and z['channel'] == channel], key=lambda z: (z['x'], z['id']))
        demand(family['observation_ids'] == [z['id'] for z in pts], 'family source coverage')
        point_map = {z['id']: z for z in pts}
        lines = [(Q(0), Q(0))]+[((i['lower']-j['upper'])/2, -cost(i['x'], j['x'], shape)/2) for i in pts for j in pts]
        curve = family['curve']; demand(isinstance(curve, list) and curve, 'nonempty continuous envelope')
        previous_end = Q(0); previous_a = previous_b = None
        for index, segment in enumerate(curve):
            demand(set(segment) == {'L_lo', 'L_hi', 'a', 'b', 'witness'}, 'segment keys')
            lo = Q(segment['L_lo']); hi = None if segment['L_hi'] is None else Q(segment['L_hi'])
            a, b = Q(segment['a']), Q(segment['b'])
            demand(lo == previous_end and lo >= 0 and (hi is None and index == len(curve)-1 or hi is not None and hi > lo), 'complete segment coverage')
            demand((a, b) == witness_line(segment['witness'], point_map, shape), 'active segment lower certificate')
            if previous_a is not None:
                demand(previous_a+previous_b*lo == a+b*lo and previous_b < b, 'continuous convex joins')
            for c, d in lines:
                demand(a+b*lo >= c+d*lo, 'whole envelope left bound')
                if hi is None:
                    demand(b >= d, 'whole envelope infinite tail')
                else:
                    demand(a+b*hi >= c+d*hi, 'whole envelope right bound')
                pair_checks += 1
            demand(b <= 0 and (hi is not None or b == 0), 'nonincreasing nonnegative envelope tail')
            previous_end, previous_a, previous_b = hi, a, b
        demand(previous_end is None, 'unbounded slope coverage')
        demand(len(family['samples']) == len(inp['slope_caps']), 'slope query denominator')
        for query, word in zip(family['samples'], inp['slope_caps'], strict=True):
            demand(set(query) == {'L', 'epsilon', 'witness', 'values'} and Q(query['L']) == Q(word), 'slope query identity')
            cap, epsilon = Q(query['L']), Q(query['epsilon'])
            demand(epsilon >= 0, 'nonnegative epsilon')
            a, b = witness_line(query['witness'], point_map, shape)
            demand(epsilon == a+b*cap, 'sharp query dual certificate')
            primal_checks += primal(pts, shape, cap, epsilon, query['values']); propagated_primals += 1
        demand(len(family['budgets']) == len(inp['extra_absolute_coefficient_budgets']), 'budget denominator')
        for query, word in zip(family['budgets'], inp['extra_absolute_coefficient_budgets'], strict=True):
            demand(set(query) == {'epsilon', 'status', 'minimum_L', 'witness', 'values'} and Q(query['epsilon']) == Q(word), 'budget identity')
            epsilon = Q(word); a, b = witness_line(query['witness'], point_map, shape)
            if query['status'] == 'IMPOSSIBLE_FOR_ANY_L':
                demand(query['minimum_L'] is None and query['values'] is None and b == 0 and a > epsilon, 'impossible budget obstruction')
            else:
                demand(query['status'] == 'FEASIBLE_WITH_FINITE_L' and query['minimum_L'] is not None, 'budget status')
                cap = Q(query['minimum_L']); demand(cap >= 0, 'nonnegative minimum slope')
                demand((cap == 0 and query['witness'] is None) or (cap > 0 and b < 0 and a+b*cap == epsilon), 'sharp budget lower certificate')
                primal_checks += primal(pts, shape, cap, epsilon, query['values']); propagated_primals += 1
    comparisons = []
    for pair in inp['pairs']:
        for channel in inp['channels']:
            for shape in inp['shape_families']:
                group = {f['cohort']: f for f in report['families'] if (f['propeller'], f['channel'], f['shape']) == (pair['id'], channel, shape)}
                for k, cap in enumerate(map(Q, inp['slope_caps'])):
                    low, high, pool = [Q(group[c]['samples'][k]['epsilon']) for c in ['LOW', 'HIGH', 'POOLED']]
                    demand(pool >= max(low, high), 'pooling cannot reduce required allowance')
                    comparisons.append({'propeller': pair['id'], 'channel': channel, 'shape': shape, 'L': cap,
                        'single_run_floor': max(low, high), 'pooled_epsilon': pool, 'pooling_extra': pool-max(low, high)})
    demand(report['pooling_comparisons'] == pack(comparisons), 'complete pooled controls')
    families = report['families']
    summary = {'source_files': 6, 'source_rows': 106, 'coefficient_observations': 212, 'families': 36,
        'hull_segments': sum(len(f['curve']) for f in families), 'slope_cap_queries': sum(len(f['samples']) for f in families),
        'error_budget_queries': sum(len(f['budgets']) for f in families),
        'impossible_budget_queries': sum(b['status'] == 'IMPOSSIBLE_FOR_ANY_L' for f in families for b in f['budgets']),
        'pooling_comparisons': len(comparisons), 'strict_pooling_extra_at_declared_caps': sum(c['pooling_extra'] > 0 for c in comparisons)}
    demand(report['summary'] == summary, 'summary denominator')
    return {'status': 'PASS', 'version': VERSION, 'freeze_sha256': pin, 'study_sha256': study_pin, 'summary': summary,
        'segment_pair_certificates_checked': pair_checks, 'primal_pair_and_interval_checks': primal_checks,
        'independent_path_feasible_assignments': propagated_primals, 'separate_source_parser': True,
        'primary_hull_algorithm_imported': False, 'formal_proof_checker': False,
        'shared_written_theorem_and_exact_rationals': True, 'limits': p['limits']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256'); parser.add_argument('--candidate'); args = parser.parse_args()
    target = HERE / 'results/study.json'
    demand(sha(target) == args.study_sha256, 'external study pin')
    try:
        result = verify(load(args.candidate or target), args.freeze_sha256, args.study_sha256)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        print(encoded({'status': 'REFUSED', 'errors': [{'code': 'curve_compatibility_refused', 'message': str(exc)}]}).decode(), end='')
        raise SystemExit(2)
    if args.candidate:
        raise ValueError('candidate unexpectedly admitted')
    output = HERE / 'results/audit.json'
    if args.action == 'capture':
        write(output, result)
    else:
        demand(args.audit_sha256 and sha(output) == args.audit_sha256 and output.read_bytes() == encoded(result), 'exact independent replay')
    print({'status': 'PASS', 'audit_sha256': sha(output), 'segment_pairs': result['segment_pair_certificates_checked'], 'independent_primals': result['independent_path_feasible_assignments']})
