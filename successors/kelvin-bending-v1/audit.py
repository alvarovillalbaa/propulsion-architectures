"""Fubini, normalized phasors and binary-search roots; no primary import."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record
import source


def need(ok, why):
    if not ok:
        raise ValueError(why)


def roots(x, bits=112):
    x = Q(x)
    need(x >= 0 and type(bits) is int and bits > 0, 'root domain')
    scale = 2**bits
    low, high = 0, scale*(x.numerator//x.denominator+1)+1
    while high-low > 1:
        mid = (low+high)//2
        if mid*mid*x.denominator <= x.numerator*scale*scale:
            low = mid
        else:
            high = mid
    out = Q(low, scale)
    return [out, out if out*out == x else Q(high, scale)]


def trace(parts, r0):
    """Swap T/H integration: integrate mu(y)(r0+y)*int (y-s)/B(s)ds."""
    first = zeroth = total = Q(0)
    for part in parts:
        a, b, rigidity, density = [Q(part[k]) for k in ['a', 'b', 'B', 'mu']]
        c0 = -first+a*a/(2*rigidity)
        c1 = zeroth-a/rigidity
        c2 = 1/(2*rigidity)
        coeff = [r0*c0, c0+r0*c1, c1+r0*c2, c2]
        total += density*sum((v*(b**(j+1)-a**(j+1))/(j+1) for j, v in enumerate(coeff)), Q(0))
        first += (b*b-a*a)/(2*rigidity)
        zeroth += (b-a)/rigidity
    need(total > 0, 'positive independent trace')
    return total


def modal(lam, t, alpha, tau):
    x = t/lam
    y2 = t*(alpha/lam+tau)**2
    return (x*x+y2)/((1-x)**2+y2)


def bound(interval, t, alphas, taus, eta):
    L, U = map(Q, interval)
    t, eta = Q(t), Q(eta)
    aa, ab = map(Q, alphas)
    ta, tb = map(Q, taus)
    need(0 < L <= U and t >= 0 and 0 <= aa <= ab and 0 <= ta <= tb and 0 <= eta < 1, 'operator domain')
    separation = 'PROVEN_BELOW_FIRST_MODE' if t < L else 'SEPARATION_UNRESOLVED' if t < U else 'NOT_BELOW_FIRST_MODE'
    f = [t*v*v/(1+t*v*v) for v in [ta, tb]]
    out = {'separation': separation, 'high_mode_floor_squared_interval': f,
        'rayleigh_worst_squared_error_interval': None, 'rayleigh_best_squared_error_interval': None,
        'perturbation_norm_squared_upper': None, 'worst_squared_error_interval': None, 'best_squared_error_interval': None}
    if t >= L:
        if ta == 0:
            out['response_status'] = 'PARENT_SEPARATION_BOUNDARY_RETAINED'
        else:
            inverse = 1/(t*ta*ta*(1-eta)**2)
            top = (1+roots(inverse)[1])**2
            out.update(response_status='POSITIVE_VISCOSITY_INVERTIBLE', worst_squared_error_interval=[f[1], top], best_squared_error_interval=[f[0], top])
        return out
    corners = [[modal(lam, t, a, tau) for lam in [U, L]] for a, tau in [(aa, ta), (ab, tb)]]
    worst = [max(c[i] for c in corners) for i in [0, 1]]
    best = [min(c[i] for c in corners) for i in [0, 1]]
    margin = (L-t)/L
    defect = (eta/margin)**2*(t*tb*tb)/(margin*margin+t*tb*tb)
    out.update(response_status='SUBCRITICAL_FORM_BOUND', rayleigh_worst_squared_error_interval=worst,
        rayleigh_best_squared_error_interval=best, perturbation_norm_squared_upper=defect)
    if defect == 0:
        out.update(worst_squared_error_interval=worst, best_squared_error_interval=best)
    else:
        radius = roots(defect)[1]
        intervals = []
        for reference, tail in [(worst, f[1]), (best, f[0])]:
            bottom = max(Q(0), roots(reference[0])[0]-radius)
            intervals.append([max(bottom*bottom, tail), (roots(reference[1])[1]+radius)**2])
        out.update(worst_squared_error_interval=intervals[0], best_squared_error_interval=intervals[1])
    return out


def classify(row, b):
    limit = Q(b)*Q(b)
    if row['worst_squared_error_interval'] is None:
        return row['separation']
    if Q(row['worst_squared_error_interval'][1]) <= limit:
        return 'ROBUST_UNIFORM_BUDGET_CERTIFIED'
    if Q(row['best_squared_error_interval'][0]) > limit:
        return 'ALL_RATE_UNIFORM_BUDGET_REFUTED'
    if Q(row['worst_squared_error_interval'][0]) > limit:
        return 'SOME_RATE_UNIFORM_BUDGET_REFUTED'
    return 'UNIFORM_BUDGET_UNRESOLVED'


def verify(report, pin, study_sha):
    p = record.checked(pin)
    need(not any(n in sys.modules for n in ['kernel', 'study']), 'new primary module imported')
    flags = ['new_measurements', 'new_beam_or_eigenvalue_solve', 'physical_material_damping_identified',
        'actual_source_load_error_identified', 'initial_transient_certified', 'source_domains_reclassified',
        'sharp_spinning_material_norm_identified', 'native_or_consumer_admission', 'physical_validation']
    need(set(report) == {'version', 'status', 'freeze_sha256', 'parent_pins', 'counts', 'operators', 'rows', 'decisions', 'unit_roles', 'limits', 'operating_authority', *flags}, 'whole report schema')
    need((report['version'], report['status'], report['freeze_sha256']) == (record.VERSION, 'PASS', pin), 'header')
    need(report['parent_pins'] == source.PINS and report['unit_roles'] == p['unit_roles'] and report['limits'] == p['limits'], 'source/units/limits')
    need(type(report['new_measurements']) is int and report['new_measurements'] == 0 and report['operating_authority'] == 'none', 'measurement/authority')
    for name in flags[1:]:
        need(report[name] is False, 'unsupported claim:'+name)
    mass, spectrum = source.accepted()
    old_p = record.load(record.OWNER/'successors/modal-damping-v1/protocol.json')
    need(p['mass_cards'] == old_p['damping_cards'] and p['relative_energy_error_budgets'] == old_p['relative_energy_error_budgets'], 'source parameter roles')
    operators = []
    for op in spectrum['operators']:
        card = next(c['card'] for c in spectrum['cards'] if c['card']['card_id'] == op['card_id'])
        D = trace(source.sections(card), Q(card['root_radius_m']))
        z = Q(op['Omega_squared_s_minus2'])*D
        operators.append({'operator_id': op['operator_id'], 'card_id': op['card_id'], 'rpm': op['rpm'],
            'Omega_squared_s_minus2': op['Omega_squared_s_minus2'], 'centrifugal_trace_s2': D,
            'relative_centrifugal_form_upper': 1-1/(1+z), 'source_card_sha256': record.digest(card)})
    need(report['operators'] == record.pack(operators), 'all Fubini operator bounds')
    need(len(report['rows']) == 1872 and len(report['decisions']) == 5616, 'full cohort lengths')
    keys = ['query_id', 'case', 'rpm', 'operator_id', 'inherited_domain_status', 'forcing_order', 'forcing_squared_s_minus2', 'continuum_squared_frequency_interval_s_minus2']
    interval_fields = ['worst_squared_error_interval', 'best_squared_error_interval']
    parity = contained = 0
    decisions = []
    for old in mass['rows']:
        parent = [v for v in mass['decisions'] if v['row_id'] == old['row_id']]
        need([d['budget'] for d in parent] == p['relative_energy_error_budgets'], 'parent budget join')
        need(p['mass_cards'][old['row_id']%4] == {'id': old['damping_card'], 'alpha_interval_s_minus1': old['alpha_interval_s_minus1']}, 'mass card order')
        for material in p['material_cards']:
            rid = old['row_id']*len(p['material_cards'])+p['material_cards'].index(material)
            actual = report['rows'][rid]
            expected = {'row_id': rid, 'parent_mass_row_id': old['row_id'], **{k: old[k] for k in keys},
                'mass_card': old['damping_card'], 'alpha_interval_s_minus1': old['alpha_interval_s_minus1'],
                'material_card': material['id'], 'tau_interval_s': material['tau_interval_s'],
                **bound(old['continuum_squared_frequency_interval_s_minus2'], old['forcing_squared_s_minus2'], old['alpha_interval_s_minus1'], material['tau_interval_s'], operators[old['operator_id']]['relative_centrifugal_form_upper'])}
            need(set(actual) == set(expected), 'row schema')
            for name in expected:
                if name in interval_fields and expected[name] is not None:
                    need(type(actual[name]) is list and len(actual[name]) == 2, 'interval shape')
                    lo, hi = map(Q, actual[name])
                    e, f = expected[name]
                    need(0 <= lo <= e <= f <= hi, 'independent containment:'+name)
                    if expected['perturbation_norm_squared_upper'] == 0:
                        need([lo, hi] == [e, f], 'exact zero-defect interval')
                    contained += 1
                else:
                    need(actual[name] == record.pack(expected[name]), 'row metadata:'+name)
            for d in parent:
                status = classify(actual, d['budget'])
                if material['id'] == 'no_material_viscosity':
                    need(status == d['status'] and all(actual[n] == old[n] for n in interval_fields), 'exact mass-only parity')
                    parity += 1
                decisions.append({'row_id': rid, 'budget': d['budget'], 'status': status,
                    'parent_mass_status': d['status'], 'inherited_domain_status': old['inherited_domain_status'],
                    'every_pair_floor_refutation': Q(actual['high_mode_floor_squared_interval'][0]) > Q(d['budget'])**2,
                    'some_pair_floor_refutation': Q(actual['high_mode_floor_squared_interval'][1]) > Q(d['budget'])**2})
    need(report['decisions'] == decisions, 'all decisions and source labels')
    counts = {'source_views': 26, 'operator_speed_pairs': len(operators), 'source_queries': 156, 'parent_mass_rows': len(mass['rows']),
        'query_material_roles': len(report['rows']), 'budget_roles': len(decisions), 'exact_parent_mass_decision_parities': parity,
        'decision_statuses': dict(Counter(d['status'] for d in decisions)), 'response_statuses': dict(Counter(r['response_status'] for r in report['rows'])),
        'every_pair_floor_refutations': sum(d['every_pair_floor_refutation'] for d in decisions),
        'some_pair_floor_refutations': sum(d['some_pair_floor_refutation'] for d in decisions),
        'extended_roles_without_parent_separation': sum(r['response_status'] == 'POSITIVE_VISCOSITY_INVERTIBLE' for r in report['rows'])}
    need(report['counts'] == counts and parity == 1872, 'all counts')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha, 'counts': counts,
        'operator_Fubini_integrals': 17, 'interval_containments': contained, 'rows_rebuilt': 1872, 'decisions_rebuilt': 5616,
        'root_precision_bits': 112, 'primary_kernel_imported': False, 'old_spectral_proofs_reused_in_place': True,
        'source_Fraction_and_written_theory_shared': True, 'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    args = parser.parse_args()
    need(record.sha(record.HERE/'results/study.json') == args.study_sha256, 'external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    r = verify(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, r)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(r):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': r['counts']}, sort_keys=True))
