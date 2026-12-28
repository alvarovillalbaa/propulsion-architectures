"""All old fixed-spin families under every measurable damping history."""
import argparse
import json
import kernel
import record

FLAGS = {'arbitrary_measurable_damping_histories': True, 'common_time_independent_Lyapunov_form': True,
    'damping_rate_or_dwell_bound_required': False, 'fixed_spin': True, 'spinup_modelled': False,
    'old_forced_phasor_guarantees_transferred': False, 'old_results_or_domains_reclassified': False,
    'new_beam_eigenvalue_solve': False, 'physical_validation': False, 'material_damping_identified': False,
    'actual_initial_energy_identified': False, 'optimal_horizon_identified': False,
    'native_or_consumer_admission': False, 'new_measurements': 0, 'operating_authority': 'none'}


def run(pin, p):
    old, kelvin = record.parents()
    prior = record.load(record.OWNER/'successors/transient-energy-v1/protocol.json')
    if any(p[k] != prior[k] for k in ['mass_cards', 'material_cards', 'lyapunov_mixes', 'energy_fraction_powers']):
        raise ValueError('unchanged cards,mixes and energy targets')
    families = []
    for f in old['families']:
        op = old['operators'][f['operator_id']]
        bounds = kernel.family(op['L_s_minus2'], op['L0_s_minus2'], op['relative_centrifugal_form_upper'],
            f['alpha_interval_s_minus1'], f['tau_interval_s'], p['lyapunov_mixes'], p['energy_fraction_powers'])
        families.append({k: f[k] for k in ['family_id', 'operator_id', 'mass_card', 'material_card', 'alpha_interval_s_minus1', 'tau_interval_s']}
            | {'source_constant_family_sha256': record.digest(f), 'source_constant_status': f['status'], **bounds})
    views, targets = [], []
    for v in old['views']:
        f = families[v['family_id']]
        views.append({**v, 'source_constant_view_role_sha256': record.digest(v), 'source_constant_status': v['status'], 'status': f['status']})
        targets.extend({'view_role_id': v['view_role_id'], 'family_id': f['family_id'], **t} for t in f['targets'])
    counts = record.counts(families, views, targets)
    if any(counts[k] != value for k, value in p['cohort'].items()):
        raise ValueError('complete registered variable-damping cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_operators_sha256': record.digest(old['operators']), 'source_constant_families_sha256': record.digest(old['families']),
        'source_constant_views_sha256': record.digest(old['views']), 'source_constant_targets_sha256': record.digest(old['target_roles']),
        'source_kelvin_rows_sha256': record.digest(kelvin['rows']), 'source_kelvin_decisions_sha256': record.digest(kelvin['decisions']),
        'operators': old['operators'], 'families': families, 'views': views, 'target_roles': targets,
        'counts': counts, 'units': p['units'], 'limits': p['limits'], **FLAGS}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact variable-damping replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
