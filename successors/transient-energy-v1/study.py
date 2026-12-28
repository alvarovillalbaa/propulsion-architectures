"""Complete fixed-spin parameter cohort for homogeneous finite-energy states."""
import argparse
from collections import Counter
import json
import kernel
import record
import source

FALSE_FLAGS = ['physical_validation', 'material_damping_identified', 'actual_initial_energy_identified',
    'actual_forced_settling_time_identified', 'optimal_horizon_identified', 'native_or_consumer_admission',
    'source_domains_reclassified', 'new_eigenvalue_solve', 'formal_proof_checker', 'spinup_modelled']


def run(pin, p):
    k, b, operators = source.inputs(p)
    families = []
    for op in operators:
        for alpha in p['mass_cards']:
            for tau in p['material_cards']:
                bounds = kernel.family(op['L_s_minus2'], op['L0_s_minus2'], op['relative_centrifugal_form_upper'],
                    alpha['alpha_interval_s_minus1'], tau['tau_interval_s'], p['lyapunov_mixes'], p['energy_fraction_powers'])
                families.append({'family_id': len(families), 'operator_id': op['operator_id'], 'mass_card': alpha['id'],
                    'material_card': tau['id'], 'alpha_interval_s_minus1': alpha['alpha_interval_s_minus1'],
                    'tau_interval_s': tau['tau_interval_s'], **bounds})
    views, roles = [], []
    for vid, old in enumerate(b['views']):
        if old['operator_id'] != operators[old['operator_id']]['operator_id']:
            raise ValueError('source view/operator join')
        for f in families:
            if f['operator_id'] != old['operator_id']:
                continue
            views.append({'view_role_id': len(views), 'source_view_index': vid, 'source_view_sha256': record.digest(old),
                **old, 'family_id': f['family_id'], 'status': f['status']})
            for t in f['targets']:
                roles.append({'view_role_id': views[-1]['view_role_id'], 'family_id': f['family_id'], **t})
    counts = {'source_views': len(b['views']), 'operator_speed_pairs': len(operators), 'parameter_rectangles': 12,
        'operator_families': len(families), 'view_parameter_roles': len(views), 'energy_target_roles': len(roles),
        'lyapunov_candidates': sum(len(f['candidates']) for f in families),
        'candidate_target_certificates': sum(len(c['targets']) for f in families for c in f['candidates']),
        'family_statuses': dict(Counter(f['status'] for f in families)),
        'view_statuses': dict(Counter(v['status'] for v in views)), 'target_statuses': dict(Counter(t['status'] for t in roles)),
        'source_kelvin_rows_retained': len(k['rows']), 'source_kelvin_decisions_retained': len(k['decisions'])}
    if any(counts[n] != v for n, v in p['cohort'].items()):
        raise ValueError('complete registered transient cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_views_sha256': record.digest(b['views']), 'source_kelvin_rows_sha256': record.digest(k['rows']),
        'source_kelvin_decisions_sha256': record.digest(k['decisions']), 'counts': counts, 'operators': operators,
        'families': families, 'views': views, 'target_roles': roles, 'units': p['units'], 'limits': p['limits'],
        'new_measurements': 0, 'operating_authority': 'none', **{n: False for n in FALSE_FLAGS}}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    s = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, s)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(s):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': s['counts']}, sort_keys=True))
