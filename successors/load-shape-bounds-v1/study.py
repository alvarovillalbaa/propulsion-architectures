"""Frozen exact operator study over all registered source/cap slots."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json

import model
import record


def build(pin):
    protocol = record.checked(pin)
    sources, slots, approaches = [], [], []
    for case in record.source_cases(protocol):
        kernel = model.kernels(case['sections'])
        force, moment = model.moments(case['aerodynamic'])
        body = model.functional(kernel, case['body'])
        source_aero = model.functional(kernel, case['aerodynamic'])
        parent_delta = body+source_aero-case['inherited_tip_deflection_m']
        if abs(parent_delta) > Q('1e-11'):
            raise ValueError('source decimal operator no longer reproduces parent diagnostic')
        sources.append({**case, 'kernel': kernel, 'aerodynamic_force_N': force,
            'aerodynamic_root_moment_N_m': moment, 'body_tip_deflection_m': body,
            'source_aerodynamic_tip_deflection_m': source_aero,
            'source_total_tip_deflection_m': body+source_aero, 'parent_decimal_reinterpretation_difference_m': parent_delta})
        for label in protocol['cap_ratios_relative_to_mean_aerodynamic_load']:
            cap = None if label == 'unbounded' else Q(label)
            result = model.bounds(case['sections'], force, moment, cap)
            slot = {'case': case['case'], 'cap_ratio': label, 'inherited_domain_status': case['inherited_domain_status'], **result}
            if 'lower_m' in result:
                slot.update(total_lower_m=body+result['lower_m'], total_upper_m=body+result['upper_m'])
                inside = cap is None or all(max(r['q0'], r['q1']) <= cap*force/case['sections'][-1]['b'] for r in case['aerodynamic'])
                slot['source_load_within_cap'] = inside
                if inside and not result['lower_m'] <= source_aero <= result['upper_m']:
                    raise ValueError('admitted source shape outside sharp operator bounds')
            slots.append(slot)
        if force:
            relaxed = slots[-1]
            last = kernel[-1]
            h = last['b']-last['a']
            lip = sum(j*c*h**(j-1) for j, c in enumerate(last['coefficients']) if j)
            curvature = max((kernel[-1]['b']-s['a'])/s['EI'] for s in case['sections'])
            old = None
            for n in [4, 8, 12]:
                finite = model.bounds(case['sections'], force, moment, Q(2**n))
                ell = finite['occupied_length_m']
                e0, e1 = finite['lower_m']-relaxed['lower_m'], relaxed['upper_m']-finite['upper_m']
                bounds = [force*curvature*ell**2/24, force*lip*ell]
                if not 0 < e0 <= bounds[0] or not 0 < e1 <= bounds[1] or old and not (e0 < old[0] and e1 < old[1]):
                    raise ValueError('finite-density approach certificate differs')
                approaches.append({'case': case['case'], 'cap_ratio': 2**n,
                    'lower_excess_m': e0, 'upper_deficit_m': e1,
                    'lower_error_bound_m': bounds[0], 'upper_error_bound_m': bounds[1]})
                old = e0, e1
    if len(slots) != protocol['scheduled_slots']:
        raise ValueError('registered matrix closure differs')
    return model.stringify({'version': record.VERSION, 'freeze_sha256': pin, 'status': 'PASS_WRITTEN_OPERATOR_ONLY',
        'sources': sources, 'slots': slots, 'finite_density_limit_approaches': approaches,
        'counts': {'sources': len(sources), 'slots': len(slots), 'status_counts': dict(Counter(r['status'] for r in slots)),
            'finite_density_approaches': len(approaches), 'inherited_outside_domain_cases': sum(s['inherited_domain_status'] == 'outside_declared_1D_domain' for s in sources)},
        'new_measurements': 0, 'physical_deflection_bounds': False, 'native_model_or_consumer_admitted': False,
        'formal_proof_checker': False, 'operating_authority': 'none', 'limits': protocol['limits']})


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    args = p.parse_args()
    if args.mode == 'capture':
        record.checked(args.freeze_sha256)
        record.exclusive(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256,
            'mode': 'capture', 'preserve_on_failure': True})
    result = build(args.freeze_sha256)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.exclusive(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': result['status'], 'sha256': record.sha(path), 'counts': result['counts']}))


if __name__ == '__main__':
    main()
