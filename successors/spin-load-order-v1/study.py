"""Frozen source hypothesis and interval-order study; no new continuum solve."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json

import record
import science


def compare(slow, fast):
    low, high = Q(slow[0])-Q(fast[1]), Q(slow[1])-Q(fast[0])
    if low > high:
        raise ValueError('source interval reversed')
    status = 'EXACT_EQUALITY' if low == high == 0 else 'STRICT_ORDER' if low > 0 else 'CONTRARY_INTERVAL' if high < 0 else 'UNRESOLVED_OVERLAP'
    return {'slow_interval': slow, 'fast_interval': fast, 'slow_minus_fast': [str(low), str(high)], 'status': status}


def build(pin):
    p = record.checked(pin)
    parent = record.load(record.OWNER/p['source_spanwise_path'])
    hypotheses = [science.stress_hypotheses(r) for r in parent['rows']]
    if len(hypotheses) != 8:
        raise ValueError('source hypothesis closure differs')
    shapes = record.load(record.OWNER/p['source_load_shape_path'])
    transport = [{'source_slot': i, 'case': s['case'], 'cap_ratio': s['cap_ratio'], 'source_status': s['status'],
        'inherited_domain_status': s['inherited_domain_status'],
        'consequence': 'INFEASIBLE_CLASS_UNCHANGED' if s['status'].startswith('INFEASIBLE') else 'EXTREMIZER_FORM_PRESERVED_ALL_FINITE_OMEGA',
        'new_spinning_endpoint_values_evaluated': False} for i, s in enumerate(shapes['slots'])]
    if len(transport) != 40:
        raise ValueError('source load-class closure differs')
    old = record.load(record.OWNER/p['source_continuum_path'])
    if old['status'] != 'PASS' or len(old['continuum_references']) != 6 or old['physical_validation']:
        raise ValueError('unaccepted continuum source')
    refs = {r['case_id']: r for r in old['continuum_references']}
    rows = []
    for shape in p['shapes']:
        for low, high in p['speed_pairs_rpm']:
            slow, fast = [refs[f'nasa6061-{shape}-rpm{rpm}'] for rpm in (low, high)]
            if any(r['status'] != 'certified_reference' or len(r['nodes']) != 65 for r in (slow, fast)):
                raise ValueError('complete certified source profile required')
            for i in range(65):
                a, b = slow['nodes'][i], fast['nodes'][i]
                if a['index'] != i or b['index'] != i or a['radius_m'] != b['radius_m']:
                    raise ValueError('source node identities differ')
                for field in p['quantities']:
                    rows.append({'shape': shape, 'slow_rpm': low, 'fast_rpm': high,
                        'quantity': field, 'node_index': i, 'radius_m': a['radius_m'], **compare(a[field], b[field])})
            rows.append({'shape': shape, 'slow_rpm': low, 'fast_rpm': high,
                'quantity': 'root_bending_moment_N_m', 'node_index': 0, 'radius_m': slow['nodes'][0]['radius_m'],
                **compare(slow['root_bending_moment_N_m'], fast['root_bending_moment_N_m'])})
    if len(rows) != 786:
        raise ValueError('whole comparison matrix differs')
    return science.stringify({'version': record.VERSION, 'freeze_sha256': pin, 'status': 'PASS_WRITTEN_THEOREM_AND_REUSED_INTERVALS',
        'prestress_hypotheses': hypotheses, 'source_load_class_transport': transport,
        'source_interval_comparisons': rows, 'increasing_tension_counterexample': science.counterexample(),
        'counts': {'source_cases': 8, 'prestress_cells': sum(len(r['cells']) for r in hypotheses), 'source_load_classes': 40,
            'reused_continuum_cases': 6, 'profile_order_slots': 780, 'root_moment_order_slots': 6,
            'order_status_counts': dict(Counter(r['status'] for r in rows)),
            'inherited_outside_domain_cases': sum(r['inherited_domain_status'] == 'outside_declared_1D_domain' for r in hypotheses)},
        'new_continuum_solves': 0, 'new_spinning_optimum_values_evaluated': False, 'new_measurements': 0,
        'formal_proof_checker': False, 'physical_validation': False, 'native_or_consumer_admission': False,
        'operating_authority': 'none', 'limits': p['limits']})


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    a = p.parse_args()
    if a.mode == 'capture':
        record.checked(a.freeze_sha256)
        record.exclusive(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    result = build(a.freeze_sha256)
    path = record.HERE/'results/study.json'
    if a.mode == 'capture':
        record.exclusive(path, result)
    elif record.sha(path) != a.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact replay differs')
    print(json.dumps({'status': result['status'], 'sha256': record.sha(path), 'counts': result['counts']}))


if __name__ == '__main__':
    main()
