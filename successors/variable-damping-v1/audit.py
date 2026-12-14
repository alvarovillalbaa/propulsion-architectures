"""Separate complete scalar common-form and source-join reconstruction."""
import argparse
import json
import independent
import record


def evaluate(s, pin, study_sha, p):
    old, kelvin = record.parents()
    prior = record.load(record.OWNER/'successors/transient-energy-v1/protocol.json')
    if any(p[k] != prior[k] for k in ['mass_cards', 'material_cards', 'lyapunov_mixes', 'energy_fraction_powers']):
        raise ValueError('secondary unchanged cards and targets')
    families = []
    for source in old['families']:
        op = old['operators'][source['operator_id']]
        rebuilt = independent.family(op['L_s_minus2'], op['L0_s_minus2'], op['relative_centrifugal_form_upper'],
            source['alpha_interval_s_minus1'], source['tau_interval_s'], p['lyapunov_mixes'], p['energy_fraction_powers'])
        families.append({k: source[k] for k in ['family_id', 'operator_id', 'mass_card', 'material_card', 'alpha_interval_s_minus1', 'tau_interval_s']}
            | {'source_constant_family_sha256': record.digest(source), 'source_constant_status': source['status'], **rebuilt})
    views, targets = [], []
    for source in old['views']:
        family = families[source['family_id']]
        views.append({**source, 'source_constant_view_role_sha256': record.digest(source), 'source_constant_status': source['status'], 'status': family['status']})
        for target in family['targets']:
            targets.append({'view_role_id': source['view_role_id'], 'family_id': source['family_id'], **target})
    counts = record.counts(families, views, targets)
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_operators_sha256': record.digest(old['operators']), 'source_constant_families_sha256': record.digest(old['families']),
        'source_constant_views_sha256': record.digest(old['views']), 'source_constant_targets_sha256': record.digest(old['target_roles']),
        'source_kelvin_rows_sha256': record.digest(kelvin['rows']), 'source_kelvin_decisions_sha256': record.digest(kelvin['decisions']),
        'operators': old['operators'], 'families': families, 'views': views, 'target_roles': targets,
        'counts': counts, 'units': p['units'], 'limits': p['limits'], 'arbitrary_measurable_damping_histories': True,
        'common_time_independent_Lyapunov_form': True, 'damping_rate_or_dwell_bound_required': False,
        'fixed_spin': True, 'spinup_modelled': False, 'old_forced_phasor_guarantees_transferred': False,
        'old_results_or_domains_reclassified': False, 'new_beam_eigenvalue_solve': False,
        'physical_validation': False, 'material_damping_identified': False, 'actual_initial_energy_identified': False,
        'optimal_horizon_identified': False, 'native_or_consumer_admission': False, 'new_measurements': 0, 'operating_authority': 'none'}
    if record.encoded(s) != record.encoded(expected):
        raise ValueError('complete separate variable-damping reconstruction mismatch')
    if any(counts[k] != value for k, value in p['cohort'].items()):
        raise ValueError('secondary full cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': counts, 'source_operator_bounds_rejoined': 17, 'source_geometry_or_spectral_bounds_recomputed': False,
        'common_Lyapunov_witnesses_rebuilt': 561, 'candidate_horizons_rebuilt': 1683, 'view_target_joins_rebuilt': 936,
        'primary_kernel_or_study_imported': False, 'pure_scalar_root_caches_may_be_reused': True,
        'shared': 'Source constants,data,Fraction,I/O,metadata and written nonautonomous energy argument',
        'formal_proof_checker': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if record.sha(record.HERE/'results/study.json') != args.study_sha256:
        raise ValueError('external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = evaluate(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256, p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact variable-damping audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
