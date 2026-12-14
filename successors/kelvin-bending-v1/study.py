"""Complete retained beam cohort under material-rate bending viscosity."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source

FLAGS = ['new_measurements', 'new_beam_or_eigenvalue_solve', 'physical_material_damping_identified',
    'actual_source_load_error_identified', 'initial_transient_certified', 'source_domains_reclassified',
    'sharp_spinning_material_norm_identified', 'native_or_consumer_admission', 'physical_validation']
KEYS = ['query_id', 'case', 'rpm', 'operator_id', 'inherited_domain_status', 'forcing_order',
        'forcing_squared_s_minus2', 'continuum_squared_frequency_interval_s_minus2']


def run(pin, p):
    mass, spectrum = source.accepted()
    old_protocol = record.load(record.OWNER/'successors/modal-damping-v1/protocol.json')
    if p['mass_cards'] != old_protocol['damping_cards'] or p['relative_energy_error_budgets'] != old_protocol['relative_energy_error_budgets']:
        raise ValueError('old parameter/budget cards')
    operators = []
    for op in spectrum['operators']:
        card = next(c['card'] for c in spectrum['cards'] if c['card']['card_id'] == op['card_id'])
        trace = kernel.centrifugal_trace(source.sections(card), Q(card['root_radius_m']))
        z = Q(op['Omega_squared_s_minus2'])*trace
        operators.append({'operator_id': op['operator_id'], 'card_id': op['card_id'], 'rpm': op['rpm'],
            'Omega_squared_s_minus2': op['Omega_squared_s_minus2'], 'centrifugal_trace_s2': trace,
            'relative_centrifugal_form_upper': z/(1+z), 'source_card_sha256': record.digest(card)})
    rows, decisions = [], []
    parity = 0
    for old in mass['rows']:
        parent = [d for d in mass['decisions'] if d['row_id'] == old['row_id']]
        if [d['budget'] for d in parent] != p['relative_energy_error_budgets']:
            raise ValueError('complete old budget join')
        if p['mass_cards'][old['row_id']%4] != {'id': old['damping_card'], 'alpha_interval_s_minus1': old['alpha_interval_s_minus1']}:
            raise ValueError('mass-card order')
        for card in p['material_cards']:
            result = kernel.enclose(old['continuum_squared_frequency_interval_s_minus2'], old['forcing_squared_s_minus2'],
                old['alpha_interval_s_minus1'], card['tau_interval_s'], operators[old['operator_id']]['relative_centrifugal_form_upper'])
            row = {'row_id': len(rows), 'parent_mass_row_id': old['row_id'], **{k: old[k] for k in KEYS},
                'mass_card': old['damping_card'], 'alpha_interval_s_minus1': old['alpha_interval_s_minus1'],
                'material_card': card['id'], 'tau_interval_s': card['tau_interval_s'], **result}
            rows.append(row)
            for d in parent:
                status = kernel.decision(result, d['budget'])
                if card['id'] == 'no_material_viscosity':
                    if status != d['status'] or result['worst_squared_error_interval'] != (None if old['worst_squared_error_interval'] is None else [Q(v) for v in old['worst_squared_error_interval']]) or result['best_squared_error_interval'] != (None if old['best_squared_error_interval'] is None else [Q(v) for v in old['best_squared_error_interval']]):
                        raise ValueError('exact old mass model parity')
                    parity += 1
                decisions.append({'row_id': row['row_id'], 'budget': d['budget'], 'status': status,
                    'parent_mass_status': d['status'], 'inherited_domain_status': old['inherited_domain_status'],
                    'every_pair_floor_refutation': result['high_mode_floor_squared_interval'][0] > Q(d['budget'])**2,
                    'some_pair_floor_refutation': result['high_mode_floor_squared_interval'][1] > Q(d['budget'])**2})
    counts = {'source_views': 26, 'operator_speed_pairs': len(operators), 'source_queries': 156, 'parent_mass_rows': len(mass['rows']),
        'query_material_roles': len(rows), 'budget_roles': len(decisions), 'exact_parent_mass_decision_parities': parity,
        'decision_statuses': dict(Counter(d['status'] for d in decisions)),
        'response_statuses': dict(Counter(r['response_status'] for r in rows)),
        'every_pair_floor_refutations': sum(d['every_pair_floor_refutation'] for d in decisions),
        'some_pair_floor_refutations': sum(d['some_pair_floor_refutation'] for d in decisions),
        'extended_roles_without_parent_separation': sum(r['response_status'] == 'POSITIVE_VISCOSITY_INVERTIBLE' for r in rows)}
    if (len(rows), len(decisions), parity) != (1872, 5616, 1872):
        raise ValueError('whole registered matrix')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'counts': counts, 'operators': operators, 'rows': rows, 'decisions': decisions, 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        **{k: 0 if k == 'new_measurements' else False for k in FLAGS}, 'operating_authority': 'none'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    r = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, r)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(r):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': r['counts']}, sort_keys=True))
