"""Exact interpolatory quadrature and reverse elimination; no kernel import."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
import json
import inputs
import record


def check(ok, why):
    if not ok:
        raise ValueError(why)


@lru_cache(maxsize=None)
def quadrature_weights(degree=14):
    weights = []
    nodes = [Q(i, degree) for i in range(degree + 1)]
    for i, node in enumerate(nodes):
        poly = [Q(1)]
        divisor = Q(1)
        for j, other in enumerate(nodes):
            if i == j:
                continue
            next_poly = [Q(0)] * (len(poly) + 1)
            for k, coefficient in enumerate(poly):
                next_poly[k] -= other * coefficient
                next_poly[k + 1] += coefficient
            poly = next_poly
            divisor *= node - other
        weights.append(sum(c / (j + 1) for j, c in enumerate(poly)) / divisor)
    check(all(sum(w * x ** j for w, x in zip(weights, nodes, strict=True)) == Q(1, j + 1) for j in range(degree + 1)), 'quadrature exactness failed')
    return tuple(weights)


def integrate(function, a, b):
    weights = quadrature_weights()
    return (b - a) * sum(w * function(a + (b - a) * Q(i, 14)) for i, w in enumerate(weights))


def card_moments(card):
    sec = [{k: Q(v) for k, v in c.items()} for c in card['sections']]
    check(sec and sec[0]['a'] == 0 and Q(card['root_radius_m']) >= 0, 'audit radial root')
    for i, s in enumerate(sec):
        check(s['b'] > s['a'] and min(s['B'], s['mu']) > 0 and (i == 0 or s['a'] == sec[i - 1]['b']), 'audit geometry domain')
    length, radius = sec[-1]['b'], Q(card['root_radius_m'])
    trace = Q(0)
    bending, mass, tension = [Q(0)] * 15, [Q(0)] * 15, [Q(0)] * 15
    for i, s in enumerate(sec):
        a, b, mu, rigidity = s['a'], s['b'], s['mu'], s['B']
        def compliance(x):
            value = (x - a) ** 3 / (3 * rigidity)
            for old in sec[:i]:
                c, d = old['a'], old['b']
                value += ((x - c) ** 3 - (x - d) ** 3) / (3 * old['B'])
            return value
        trace += mu * integrate(compliance, a, b)
        def prestress(x):
            value = mu * ((radius + b) ** 2 - (radius + x) ** 2) / 2
            for outer in sec[i + 1:]:
                value += outer['mu'] * ((radius + outer['b']) ** 2 - (radius + outer['a']) ** 2) / 2
            return value
        for power in range(15):
            bending[power] += rigidity * integrate(lambda x: x ** power, a, b)
            mass[power] += mu * integrate(lambda x: x ** power, a, b)
            if power <= 12:
                tension[power] += integrate(lambda x: prestress(x) * x ** power, a, b)
    aa, gg, mm = [], [], []
    for u in range(2, 8):
        arow, grow, mrow = [], [], []
        for v in range(2, 8):
            scale = length ** (u + v)
            arow.append(u * (u - 1) * v * (v - 1) * bending[u + v - 4] / scale)
            grow.append(u * v * tension[u + v - 2] / scale)
            mrow.append(mass[u + v] / scale)
        aa.append(arow)
        gg.append(grow)
        mm.append(mrow)
    return trace, aa, gg, mm


def reverse_positive(matrix):
    work = [list(row) for row in matrix]
    for k in reversed(range(len(work))):
        pivot = work[k][k]
        if pivot <= 0:
            return False
        for i in range(k):
            for j in range(k):
                work[i][j] -= work[i][k] * work[k][j] / pivot
    return True


def bracket(a, m, steps=48):
    check(reverse_positive(a) and reverse_positive(m), 'audit Ritz forms not positive')
    low, high = Q(0), a[0][0] / m[0][0]
    for _ in range(steps):
        test = (low + high) / 2
        shifted = [[a[i][j] - test * m[i][j] for j in range(len(m))] for i in range(len(m))]
        if reverse_positive(shifted):
            low = test
        else:
            high = test
    return list(map(str, [low, high]))


def validate_root(box, value):
    lo, hi = map(Q, box)
    unit = Q(1, 2 ** 64)
    check(lo >= 0 and (lo / unit).denominator == 1 and (hi / unit).denominator == 1, 'audit root grid')
    check(lo * lo <= value, 'audit root lower')
    if lo * lo == value:
        check(hi == lo, 'audit exact root not collapsed')
    else:
        check(hi == lo + unit and value < hi * hi, 'audit root upper/canonical width')


def decision(lower, upper, freq2, eps):
    if freq2 >= upper:
        return 'NOT_BELOW_FIRST_MODE', None
    if freq2 >= lower:
        return 'FIRST_MODE_SEPARATION_UNRESOLVED', None
    if freq2 == 0:
        bounds = [Q(0), Q(0)]
    else:
        bounds = [1 / (upper / freq2 - 1), 1 / (lower / freq2 - 1)]
    if bounds[1] <= eps:
        status = 'UNIFORM_ERROR_BUDGET_CERTIFIED'
    elif bounds[0] > eps:
        status = 'UNIFORM_ERROR_BUDGET_REFUTED'
    else:
        status = 'UNIFORM_ERROR_BUDGET_UNRESOLVED'
    return status, list(map(str, bounds))


def verify(report, freeze, study_sha):
    p = record.checked(freeze)
    cards, roles = inputs.sources()
    check(len(report['cards']) == 6, 'audit complete cards')
    matrices = {}
    entries = 0
    for actual, expected in zip(report['cards'], cards, strict=True):
        check(actual['card'] == expected, 'audit source card link')
        trace, a, g, m = card_moments(expected)
        check(Q(actual['compliance_trace_s2']) == trace, 'audit compliance trace')
        for key, value in [('bending_matrix', a), ('centrifugal_matrix', g), ('mass_matrix', m)]:
            check(actual[key] == [[str(x) for x in row] for row in value], 'audit polynomial matrix differs:' + key)
            entries += 36
        matrices[expected['card_id']] = (trace, a, g, m)
    expected_keys = [(card['card_id'], rpm) for card in cards for rpm in sorted({rpm for r in roles if r['card_id'] == card['card_id'] for rpm in r['rpm_values']})]
    check([(o['card_id'], o['rpm']) for o in report['operators']] == expected_keys, 'audit all operator/speed roles')
    pi = Q(p['pi_token'])
    by_key = {}
    ritz_count = 0
    for number, o in enumerate(report['operators']):
        check(o['operator_id'] == number, 'audit operator index')
        trace, a, g, m = matrices[o['card_id']]
        card = next(c for c in cards if c['card_id'] == o['card_id'])
        omega2 = (Q(o['rpm'], 30) * pi) ** 2
        lower = 1 / trace + omega2 * (1 + Q(card['root_radius_m']) / Q(card['sections'][-1]['b']))
        check(Q(o['Omega_squared_s_minus2']) == omega2, 'audit angular speed')
        check([t['dimension'] for t in o['ritz_trials']] == p['ritz_dimensions'], 'audit nested trial set')
        previous_upper = None
        for trial in o['ritz_trials']:
            dim = trial['dimension']
            stiffness = [[a[i][j] + omega2 * g[i][j] for j in range(dim)] for i in range(dim)]
            mass = [row[:dim] for row in m[:dim]]
            rebuilt = bracket(stiffness, mass, p['bisections'])
            check(trial['ritz_squared_frequency_bracket_s_minus2'] == rebuilt, 'audit reverse Ritz bracket')
            check(previous_upper is None or Q(rebuilt[1]) <= previous_upper, 'audit Ritz nesting')
            previous_upper = Q(rebuilt[1])
            ritz_count += 1
        upper = previous_upper
        check(o['continuum_squared_frequency_interval_s_minus2'] == [str(lower), str(upper)] and 0 < lower <= upper, 'audit continuum bracket')
        fbox = o['frequency_Hz_interval']
        # Only the lower root of the lower eigenvalue and upper root of the upper
        # eigenvalue are stored. Reconstruct the missing neighbor for validation.
        unit = Q(1, 2 ** 64)
        lo, hi = map(Q, fbox)
        x, y = lower / (4 * pi * pi), upper / (4 * pi * pi)
        validate_root([str(lo), str(lo if lo * lo == x else lo + unit)], x)
        validate_root([str(hi if hi * hi == y else hi - unit), str(hi)], y)
        check(o['one_per_rev_below_first_mode'] is True and lower > omega2, 'audit synchronous separation')
        by_key[o['card_id'], o['rpm']] = o
    views = []
    for r in roles:
        for rpm in r['rpm_values']:
            o = by_key[r['card_id'], rpm]
            views.append({'case': r['case'], 'rpm': rpm, 'card_id': r['card_id'], 'operator_id': o['operator_id'], 'inherited_domain_status': r['inherited_domain_status']})
    check(report['views'] == views and len(views) == 26, 'audit inherited domains/views')
    decisions = []
    for view in views:
        o = report['operators'][view['operator_id']]
        low, high = map(Q, o['continuum_squared_frequency_interval_s_minus2'])
        for order in p['forcing_orders']:
            freq2 = Q(o['Omega_squared_s_minus2']) * Q(order) ** 2
            for budget in p['relative_energy_error_budgets']:
                status, interval = decision(low, high, freq2, Q(budget))
                decisions.append({'case': view['case'], 'rpm': view['rpm'], 'operator_id': o['operator_id'], 'forcing_order': order,
                    'forcing_squared_s_minus2': str(freq2), 'budget': budget, 'status': status, 'error_norm_interval': interval})
    check(report['decisions'] == decisions and len(decisions) == 468, 'audit complete harmonic decisions')
    table = record.load(record.HERE / 'source-table.json')
    comparisons = []
    for row in table['rows']:
        o = by_key['NASA:printed-zero-offset', row['rpm']]
        lo, hi = map(Q, o['frequency_Hz_interval'])
        for method in ['analytic', 'SAPNEW']:
            value = Q(row[method + '_Hz'][0])
            printing = [value - Q('0.005'), value + Q('0.005')]
            comparisons.append({'rpm': row['rpm'], 'method': method, 'mode': 1, 'source_printed_Hz': str(value),
                'source_printing_box_Hz': list(map(str, printing)), 'new_continuum_frequency_Hz_interval': o['frequency_Hz_interval'],
                'printing_box_status': 'DISJOINT_FROM_MODEL_ENCLOSURE' if hi < printing[0] or lo > printing[1] else 'OVERLAPS_MODEL_ENCLOSURE',
                'limits': 'Printed-token fixed card and authored zero offset;not original hidden inputs or physical uncertainty.'})
    check(report['source_comparisons'] == comparisons, 'audit source comparisons')
    counts = {'source_case_roles': 8, 'inherited_cards': 5, 'numerical_benchmark_roles': 1, 'operator_cards': 6, 'operator_speed_pairs': 17,
        'source_speed_views': 26, 'Ritz_brackets': ritz_count, 'decisions': len(decisions), 'decision_statuses': dict(Counter(d['status'] for d in decisions)),
        'source_printing_comparisons': 4, 'printing_statuses': dict(Counter(c['printing_box_status'] for c in comparisons)), 'all_one_per_rev_separations': 17}
    metadata = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'parent_report_sha256': record.PINS,
        'unit_roles': p['unit_roles'], 'counts': counts, 'new_measurements': 0, 'physical_validation': False, 'native_or_consumer_admission': False,
        'operating_authority': 'none', 'actual_spatial_load_error_identified': False, 'initial_transients_or_damping_certified': False,
        'no_one_per_rev_first_mode_pole_in_written_flap_model': True, 'formal_proof_checker': False, 'limits': p['limits']}
    check(set(report) == set(metadata) | {'cards', 'operators', 'views', 'decisions', 'source_comparisons'}, 'audit report keys')
    check(all(report[k] == v for k, v in metadata.items()), 'audit metadata/count/limits')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'study_sha256': study_sha, 'summary': counts,
        'exact_matrix_entries_rebuilt_by_quadrature': entries, 'independent_compliance_traces': 6,
        'reverse_Ritz_brackets_rebuilt': ritz_count, 'energy_norm_decisions_rebuilt': 468, 'source_comparisons_rebuilt': 4,
        'primary_kernel_imported': False, 'shared_sources_conversion_Fraction_and_model': True, 'formal_proof_checker': False, 'physical_validation': False}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    path = record.HERE / 'results/study.json'
    check(record.sha(path) == a.study_sha256, 'external study identity')
    if a.mode == 'capture':
        record.exclusive(record.HERE / 'results/first-audit-attempt.json', {'study_sha256': a.study_sha256, 'preserve_on_failure': True})
    obj = verify(record.load(path), a.freeze_sha256, a.study_sha256)
    out = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.exclusive(out, obj)
    else:
        check(record.sha(out) == a.audit_sha256 and out.read_bytes() == record.encoded(obj), 'exact audit replay')
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(out), 'summary': obj['summary']}))


if __name__ == '__main__':
    main()
