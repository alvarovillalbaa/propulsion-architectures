"""Exact continuum coercivity and nested polynomial Rayleigh-Ritz upper bounds."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import inputs
import record


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sections(card):
    out = [{k: F(v) for k, v in c.items()} for c in card['sections']]
    need(bool(out) and out[0]['a'] == 0 and F(card['root_radius_m']) >= 0, 'positive radial card required')
    for i, c in enumerate(out):
        need(c['b'] > c['a'] and c['B'] > 0 and c['mu'] > 0 and (i == 0 or c['a'] == out[i - 1]['b']), 'positive contiguous sections required')
    return out


def moment(a, b, power):
    return (b ** (power + 1) - a ** (power + 1)) / (power + 1)


def trace_constant(cells):
    total = F(0)
    for i, left in enumerate(cells):
        a, b = left['a'], left['b']
        total += left['mu'] / left['B'] * (b - a) ** 4 / 12
        for right in cells[i + 1:]:
            c, d = right['a'], right['b']
            total += right['mu'] / left['B'] * ((b - a) * moment(c, d, 2) - (b * b - a * a) * moment(c, d, 1) + moment(a, b, 2) * (d - c))
    need(total > 0, 'positive compliance trace required')
    return total


def matrices(card, dimension=6):
    cells = sections(card)
    length = cells[-1]['b']
    radius = F(card['root_radius_m'])
    a = [[F(0) for _ in range(dimension)] for _ in range(dimension)]
    g = [[F(0) for _ in range(dimension)] for _ in range(dimension)]
    m = [[F(0) for _ in range(dimension)] for _ in range(dimension)]
    outboard = F(0)
    for c in reversed(cells):
        left, right, mu, rigidity = c['a'], c['b'], c['mu'], c['B']
        n0 = outboard + mu * (radius * right + right * right / 2)
        for i in range(dimension):
            for j in range(dimension):
                u, v = i + 2, j + 2
                scale = length ** (u + v)
                a[i][j] += rigidity * u * (u - 1) * v * (v - 1) * moment(left, right, u + v - 4) / scale
                m[i][j] += mu * moment(left, right, u + v) / scale
                g[i][j] += u * v * (n0 * moment(left, right, u + v - 2) - mu * radius * moment(left, right, u + v - 1) - mu / 2 * moment(left, right, u + v)) / scale
        outboard += mu * (radius * (right - left) + (right * right - left * left) / 2)
    return a, g, m


def positive_definite(matrix):
    n = len(matrix)
    factors = [[F(0) for _ in range(n)] for _ in range(n)]
    diagonal = []
    for i in range(n):
        pivot = matrix[i][i] - sum(factors[i][k] ** 2 * diagonal[k] for k in range(i))
        if pivot <= 0:
            return False
        diagonal.append(pivot)
        for j in range(i + 1, n):
            factors[j][i] = (matrix[j][i] - sum(factors[j][k] * factors[i][k] * diagonal[k] for k in range(i))) / pivot
    return True


def ritz_bracket(a, m, steps=48):
    need(positive_definite(a) and positive_definite(m), 'positive Ritz forms required')
    lo, hi = F(0), a[0][0] / m[0][0]
    for _ in range(steps):
        mid = (lo + hi) / 2
        shifted = [[a[i][j] - mid * m[i][j] for j in range(len(a))] for i in range(len(a))]
        if positive_definite(shifted):
            lo = mid
        else:
            hi = mid
    return [lo, hi]


def square_root_box(value, bits=64):
    value = F(value)
    need(value >= 0, 'nonnegative root required')
    scale = 1 << bits
    n = isqrt(value.numerator * scale * scale // value.denominator)
    exact = n * n * value.denominator == value.numerator * scale * scale
    return [str(F(n, scale)), str(F(n if exact else n + 1, scale))]


def error_decision(lower, upper, forcing2, budget):
    need(0 < lower <= upper and forcing2 >= 0 and budget >= 0, 'dynamic error domain')
    if forcing2 >= upper:
        return {'status': 'NOT_BELOW_FIRST_MODE', 'error_norm_interval': None}
    if forcing2 >= lower:
        return {'status': 'FIRST_MODE_SEPARATION_UNRESOLVED', 'error_norm_interval': None}
    low, high = forcing2 / (upper - forcing2), forcing2 / (lower - forcing2)
    status = 'UNIFORM_ERROR_BUDGET_CERTIFIED' if high <= budget else 'UNIFORM_ERROR_BUDGET_REFUTED' if low > budget else 'UNIFORM_ERROR_BUDGET_UNRESOLVED'
    return {'status': status, 'error_norm_interval': [str(low), str(high)]}


def stringify(obj):
    if isinstance(obj, F):
        return str(obj)
    if isinstance(obj, dict):
        return {k: stringify(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [stringify(v) for v in obj]
    return obj


def build(p, freeze):
    cards, roles = inputs.sources()
    pi = F(p['pi_token'])
    matrices_out, operators, by_operator = [], [], {}
    for card in cards:
        cells = sections(card)
        length, radius = cells[-1]['b'], F(card['root_radius_m'])
        trace = trace_constant(cells)
        a, g, m = matrices(card)
        matrices_out.append({'card': card, 'compliance_trace_s2': str(trace), 'bending_matrix': stringify(a), 'centrifugal_matrix': stringify(g), 'mass_matrix': stringify(m)})
        speeds = sorted({rpm for r in roles if r['card_id'] == card['card_id'] for rpm in r['rpm_values']})
        for rpm in speeds:
            omega2 = (pi * rpm / 30) ** 2
            lower = 1 / trace + omega2 * (1 + radius / length)
            trials = []
            for dimension in p['ritz_dimensions']:
                stiffness = [[a[i][j] + omega2 * g[i][j] for j in range(dimension)] for i in range(dimension)]
                mass = [row[:dimension] for row in m[:dimension]]
                bracket = ritz_bracket(stiffness, mass, p['bisections'])
                need(lower <= bracket[1], 'continuum lower exceeds variational upper')
                trials.append({'dimension': dimension, 'ritz_squared_frequency_bracket_s_minus2': list(map(str, bracket))})
            need(all(F(y['ritz_squared_frequency_bracket_s_minus2'][1]) <= F(x['ritz_squared_frequency_bracket_s_minus2'][1]) for x, y in zip(trials, trials[1:])), 'nested Ritz upper lost')
            upper = F(trials[-1]['ritz_squared_frequency_bracket_s_minus2'][1])
            op = {'operator_id': len(operators), 'card_id': card['card_id'], 'rpm': rpm, 'Omega_squared_s_minus2': str(omega2),
                'continuum_squared_frequency_interval_s_minus2': [str(lower), str(upper)], 'ritz_trials': trials,
                'frequency_Hz_interval': [square_root_box(lower / (4 * pi * pi))[0], square_root_box(upper / (4 * pi * pi))[1]],
                'one_per_rev_below_first_mode': lower > omega2}
            by_operator[card['card_id'], rpm] = op
            operators.append(op)
    views, decisions = [], []
    for role in roles:
        for rpm in role['rpm_values']:
            op = by_operator[role['card_id'], rpm]
            views.append({'case': role['case'], 'rpm': rpm, 'card_id': role['card_id'], 'operator_id': op['operator_id'], 'inherited_domain_status': role['inherited_domain_status']})
            low, high = map(F, op['continuum_squared_frequency_interval_s_minus2'])
            for order in p['forcing_orders']:
                forcing2 = F(order) ** 2 * F(op['Omega_squared_s_minus2'])
                for budget in p['relative_energy_error_budgets']:
                    decisions.append({'case': role['case'], 'rpm': rpm, 'operator_id': op['operator_id'], 'forcing_order': order,
                        'forcing_squared_s_minus2': str(forcing2), 'budget': budget, **error_decision(low, high, forcing2, F(budget))})
    table = record.load(record.HERE / 'source-table.json')
    comparisons = []
    for reference in table['rows']:
        op = by_operator['NASA:printed-zero-offset', reference['rpm']]
        low, high = map(F, op['frequency_Hz_interval'])
        for method in ['analytic', 'SAPNEW']:
            value = F(reference[method + '_Hz'][0])
            a, b = value - F(1, 200), value + F(1, 200)
            comparisons.append({'rpm': reference['rpm'], 'method': method, 'mode': 1, 'source_printed_Hz': str(value),
                'source_printing_box_Hz': [str(a), str(b)], 'new_continuum_frequency_Hz_interval': op['frequency_Hz_interval'],
                'printing_box_status': 'OVERLAPS_MODEL_ENCLOSURE' if max(low, a) <= min(high, b) else 'DISJOINT_FROM_MODEL_ENCLOSURE',
                'limits': 'Printed-token fixed card and authored zero offset;not original hidden inputs or physical uncertainty.'})
    counts = {'source_case_roles': 8, 'inherited_cards': 5, 'numerical_benchmark_roles': 1, 'operator_cards': len(cards), 'operator_speed_pairs': len(operators),
        'source_speed_views': len(views), 'Ritz_brackets': sum(len(o['ritz_trials']) for o in operators), 'decisions': len(decisions),
        'decision_statuses': dict(Counter(d['status'] for d in decisions)), 'source_printing_comparisons': len(comparisons),
        'printing_statuses': dict(Counter(c['printing_box_status'] for c in comparisons)), 'all_one_per_rev_separations': sum(o['one_per_rev_below_first_mode'] for o in operators)}
    need((len(cards), len(operators), len(views), len(decisions)) == (6, 17, 26, 468), 'registered cohort differs')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'parent_report_sha256': record.PINS,
        'unit_roles': p['unit_roles'], 'cards': matrices_out, 'operators': operators, 'views': views, 'decisions': decisions,
        'source_comparisons': comparisons, 'counts': counts, 'new_measurements': 0, 'physical_validation': False, 'native_or_consumer_admission': False,
        'operating_authority': 'none', 'actual_spatial_load_error_identified': False, 'initial_transients_or_damping_certified': False,
        'no_one_per_rev_first_mode_pole_in_written_flap_model': True, 'formal_proof_checker': False, 'limits': p['limits']}
