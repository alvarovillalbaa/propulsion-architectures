"""Separate lexical parsing and equilibrium/curvature recurrence; no model import."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
import json

import record


def displacement(sections, loads):
    cuts = sorted({x for s in sections+loads for x in [s['a'], s['b']]})
    cells = []
    for a, b in zip(cuts, cuts[1:]):
        s = next(s for s in sections if s['a'] <= a and b <= s['b'])
        q0 = q1 = Q(0)
        for load in loads:
            if load['a'] <= a and b <= load['b']:
                k = (load['q1']-load['q0'])/(load['b']-load['a'])
                q0 += load['q0']+k*(a-load['a'])
                q1 += load['q0']+k*(b-load['a'])
        cells.append({'a': a, 'b': b, 'EI': s['EI'], 'q0': q0, 'q1': q1})
    V = M = Q(0)
    for c in reversed(cells):
        c['V_outer'], c['M_outer'] = V, M
        h, p, q = c['b']-c['a'], c['q0'], c['q1']
        M, V = M+V*h+h*h*(p+2*q)/6, V+h*(p+q)/2
    slope = y = Q(0)
    for c in cells:
        h, p, q, V1, M1, EI = (c['b']-c['a'], c['q0'], c['q1'], c['V_outer'], c['M_outer'], c['EI'])
        y += slope*h+(M1*h*h/2+V1*h**3/3+(4*p+11*q)*h**4/120)/EI
        slope += (M1*h+V1*h*h/2+(p+3*q)*h**3/24)/EI
    return y, V, M, len(cells)


def raw_cases(protocol):
    raw = json.loads((record.OWNER/'successors/spanwise-blade-v1/results/diagnostic.json').read_bytes(), parse_float=Decimal)
    if [r['case'] for r in raw['rows']] != protocol['cases']:
        raise ValueError('source cases differ')
    cases = []
    for row in raw['rows']:
        inp, out = row['input'], row['result']
        origin = Q(inp['segments'][0]['r_inner_m'])
        materials = {m['material_id']: m for m in out['materials']}
        sections, aero, body = [], [], []
        for s in inp['segments']:
            a, b = Q(s['r_inner_m'])-origin, Q(s['r_outer_m'])-origin
            area = Q(s['chord_m'])*Q(s['thickness_m'])
            m = materials[s['material_id']]
            rigidity = Q(m['youngs_modulus_Pa'])*area*Q(s['thickness_m'])**2/12
            load = Q(m['density_kg_m3'])*area*Q(inp['equivalent_transverse_acceleration_m_s2'])
            sections.append({'a': a, 'b': b, 'EI': rigidity})
            aero.append({'a': a, 'b': b, 'q0': Q(s['aerodynamic_load_inner_N_m']), 'q1': Q(s['aerodynamic_load_outer_N_m'])})
            body.append({'a': a, 'b': b, 'q0': load, 'q1': load})
        cases.append((row['case'], sections, aero, body, out))
    return cases


def density(sections, force, moment, ratio, upper):
    L = sections[-1]['b']
    if not force:
        return []
    ell, mu = L/ratio, moment/force
    cap = force/ell
    if ell > L or mu < ell/2 or mu > L-ell/2:
        return None
    if ell == L:
        intervals = [(Q(0), L)]
    elif upper:
        # Solve first moment via the length of the loaded outer interval.
        outer = ell*(mu-ell/2)/(L-ell)
        intervals = [(Q(0), ell-outer), (L-outer, L)]
    else:
        intervals = [(mu-ell/2, mu+ell/2)]
    return [{'a': a, 'b': b, 'q0': cap, 'q1': cap} for a, b in intervals if b > a]


def qload(load):
    return [{k: Q(v) for k, v in s.items()} for s in load]


def point_value(sections, s):
    L, total = sections[-1]['b'], Q(0)
    for section in sections:
        a, b = section['a'], min(section['b'], s)
        if b > a:
            def primitive(x):
                return (L*s*x-(L+s)*x*x/2+x**3/3)/section['EI']
            total += primitive(b)-primitive(a)
    return total


def audit(pin, study_sha, supplied_report=None):
    protocol = record.checked(pin)
    path = record.HERE/'results/study.json'
    if record.sha(path) != study_sha:
        raise ValueError('external study differs')
    report = record.load(path) if supplied_report is None else supplied_report
    if report['status'] != 'PASS_WRITTEN_OPERATOR_ONLY' or report['freeze_sha256'] != pin or len(report['slots']) != 40:
        raise ValueError('unaccepted whole study')
    cells = comparisons = sources = approached = polynomial_checks = 0
    outcomes = Counter()
    for case, sections, aero, body, old in raw_cases(protocol):
        source = next(s for s in report['sources'] if s['case'] == case)
        original, F, M, n = displacement(sections, aero)
        body_y, _, _, nb = displacement(sections, body)
        cells += n+nb
        if (original != Q(source['source_aerodynamic_tip_deflection_m']) or body_y != Q(source['body_tip_deflection_m'])
                or F != Q(source['aerodynamic_force_N']) or M != Q(source['aerodynamic_root_moment_N_m'])
                or source['inherited_domain_status'] != old['status']):
            raise ValueError('independent source reconstruction differs')
        if (qload(source['sections']) != sections or qload(source['aerodynamic']) != aero or qload(source['body']) != body
                or Q(source['source_total_tip_deflection_m']) != original+body_y
                or Q(source['parent_decimal_reinterpretation_difference_m']) != original+body_y-Q(old['interfaces'][-1]['deflection_m'])):
            raise ValueError('source geometry/load/total/parent delta differs')
        if len(source['kernel']) != len(sections):
            raise ValueError('whole influence kernel differs')
        for cell, section in zip(source['kernel'], sections):
            a, b = section['a'], section['b']
            coefficients = list(map(Q, cell['coefficients']))
            if Q(cell['a']) != a or Q(cell['b']) != b or len(coefficients) != 4:
                raise ValueError('cubic influence cell differs')
            for fraction in [Q(0), Q(1, 3), Q(2, 3), Q(1)]:
                x = a+fraction*(b-a)
                if sum(c*(x-a)**j for j, c in enumerate(coefficients)) != point_value(sections, x):
                    raise ValueError('independent cubic identity differs')
                polynomial_checks += 1
        sources += 1
        L = sections[-1]['b']
        for label in protocol['cap_ratios_relative_to_mean_aerodynamic_load']:
            slot = next(s for s in report['slots'] if s['case'] == case and s['cap_ratio'] == label)
            outcomes[slot['status']] += 1
            if slot['inherited_domain_status'] != old['status'] or F and Q(slot['centroid_m']) != M/F:
                raise ValueError('slot source domain/centroid differs')
            if label == 'unbounded' and F:
                # Point-force compliance via exact equilibrium on its support;
                # approximate the force by symmetric density bands at n=4,8,12 below.
                mu = M/F
                low, high = F*point_value(sections, mu), F*mu/L*point_value(sections, L)
                if slot['status'] != 'SHARP_UNATTAINED_DENSITY_LIMITS':
                    raise ValueError('ordinary-density limit mislabeled')
                expected_atoms = [[[mu, F]], [[Q(0), F*(1-mu/L)], [L, F*mu/L]]]
                actual_atoms = [[[Q(v) for v in atom] for atom in slot[key]] for key in ['relaxed_lower_atoms', 'relaxed_upper_atoms']]
                if actual_atoms != expected_atoms:
                    raise ValueError('relaxed measure representation differs')
            else:
                ratio = Q(1) if label == 'unbounded' else Q(label)
                loads = [density(sections, F, M, ratio, u) for u in (False, True)]
                if F and (Q(slot['cap_N_m']) != ratio*F/L or Q(slot['occupied_length_m']) != L/ratio):
                    raise ValueError('cap parameter differs')
                if loads[0] is None:
                    if (slot['status'] != 'INFEASIBLE_CAP_MOMENTS'
                            or list(map(Q, slot['allowed_centroid_m'])) != [L/(2*ratio), L-L/(2*ratio)]):
                        raise ValueError('cap infeasibility differs')
                    continue
                values = []
                for load, key in zip(loads, ['lower_load', 'upper_load']):
                    if qload(slot[key]) != load:
                        raise ValueError('independent extremal interval construction differs')
                    y, f, m, n = displacement(sections, load)
                    cells += n
                    if (f, m) != (F, M):
                        raise ValueError('extremal force/moment differs')
                    values.append(y)
                low, high = values
                expected_status = 'UNIQUE_ZERO_LOAD' if not F else 'ATTAINED_UNIQUE_LOAD' if low == high else 'ATTAINED_DISTINCT_EXTREMA'
                if slot['status'] != expected_status:
                    raise ValueError('attainment/uniqueness differs')
            if not (low == Q(slot['lower_m']) <= Q(slot['upper_m']) == high
                    and low+body_y == Q(slot['total_lower_m']) and high+body_y == Q(slot['total_upper_m'])):
                raise ValueError('independent displacement endpoints differ')
            within = label == 'unbounded' or all(max(s['q0'], s['q1']) <= Q(label)*F/L for s in aero)
            if slot['source_load_within_cap'] is not within or within and not low <= original <= high:
                raise ValueError('parent load cap applicability differs')
            comparisons += 4
        for approach in [r for r in report['finite_density_limit_approaches'] if r['case'] == case]:
            limit = next(s for s in report['slots'] if s['case'] == case and s['cap_ratio'] == 'unbounded')
            ratio = Q(approach['cap_ratio'])
            for upper, key, field in [(False, 'lower_m', 'lower_excess_m'), (True, 'upper_m', 'upper_deficit_m')]:
                y, f, m, n = displacement(sections, density(sections, F, M, ratio, upper))
                cells += n
                delta = Q(limit[key])-y if upper else y-Q(limit[key])
                if delta != Q(approach[field]) or delta <= 0 or (f, m) != (F, M):
                    raise ValueError('ordinary-density approach differs')
                curvature = max((L-s['a'])/s['EI'] for s in sections)
                lip = sum((L*(s['b']-s['a'])-(s['b']**2-s['a']**2)/2)/s['EI'] for s in sections)
                bound = F*lip*L/ratio if upper else F*curvature*(L/ratio)**2/24
                if Q(approach['upper_error_bound_m' if upper else 'lower_error_bound_m']) != bound or delta > bound:
                    raise ValueError('quantitative convergence bound differs')
            approached += 1
    if (sources != 8 or approached != 21 or dict(outcomes) != report['counts']['status_counts']
            or report['new_measurements'] != 0 or report['physical_deflection_bounds'] is not False
            or report['native_model_or_consumer_admitted'] is not False or report['formal_proof_checker'] is not False
            or report['operating_authority'] != 'none' or report['limits'] != protocol['limits']
            or report['counts']['sources'] != 8 or report['counts']['slots'] != 40
            or report['counts']['finite_density_approaches'] != 21 or report['counts']['inherited_outside_domain_cases'] != 3):
        raise ValueError('whole-matrix boundary differs')
    return {'version': record.VERSION, 'freeze_sha256': pin, 'study_sha256': study_sha, 'status': 'PASS',
        'independent_sources': sources, 'independent_slots': 40, 'independent_recurrence_cells': cells,
        'independent_displacement_endpoints': comparisons, 'independent_finite_density_approaches': approached,
        'independent_cubic_identity_points': polynomial_checks,
        'status_counts': dict(outcomes), 'primary_model_or_source_parser_imported': False,
        'shared_written_theorem_and_source': True, 'formal_proof_checker': False, 'physical_validation': False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True)
    p.add_argument('--audit-sha256')
    args = p.parse_args()
    if args.mode == 'capture':
        record.checked(args.freeze_sha256)
        record.exclusive(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256,
            'study_sha256': args.study_sha256, 'mode': 'capture', 'preserve_on_failure': True})
    result = audit(args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.exclusive(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': result['status'], 'sha256': record.sha(path)}))


if __name__ == '__main__':
    main()
