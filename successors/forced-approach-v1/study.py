"""Complete all-phase rest-onset amplitude cohort, with factored time proofs."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source

FLAGS = {'new_measurements': 0, 'physical_validation': False, 'physical_settling_identified': False,
    'optimal_times_identified': False, 'actual_aerodynamic_load_error_identified': False,
    'native_or_consumer_admission': False, 'source_domains_reclassified': False, 'old_sine_RMS_rewritten': False,
    'new_eigenvalue_solve': False, 'spinup_modelled': False, 'arbitrary_common_forcing_phase': True,
    'incremental_initial_rest': True, 'static_amplitude_normalization': True, 'operating_authority': 'none'}


def run(pin, p):
    k, e, b, jobs, views = source.inputs(p)
    targets = []
    for job in jobs:
        f = e['families'][job['family_id']]
        op = e['operators'][job['operator_id']]
        job.update(kernel.resolvent(op['L_s_minus2'], job['forcing_squared_s_minus2'], f['alpha_interval_s_minus1'][0],
            f['tau_interval_s'][0], 1-Q(op['relative_centrifugal_form_upper'])))
        job['steady_norm_upper'] = None if job['steady_squared_norm_upper'] is None else kernel.root_upper(job['steady_squared_norm_upper'])
        for budget in p['amplitude_budgets']:
            targets.append({'target_id': len(targets), 'job_id': job['job_id'], **kernel.target(job, f, budget)})
    roles = []
    for i, old in enumerate(k['decisions']):
        view = views[old['row_id']]
        j = i%3
        if Q(old['budget']) != Q(p['amplitude_budgets'][j]):
            raise ValueError('complete source budget order')
        roles.append({'parent_decision_index': i, 'parent_decision_sha256': record.digest(old), 'parent_row_id': old['row_id'],
            'target_id': 3*view['job_id']+j, 'parent_status': old['status'], 'inherited_domain_status': old['inherited_domain_status']})
    counts = {'source_views': len(b['views']), 'operator_speed_pairs': len(e['operators']), 'source_parameter_rows': len(views),
        'source_budget_roles': len(roles), 'numeric_jobs': len(jobs), 'unique_target_certificates': len(targets), 'source_energy_families': len(e['families']),
        'job_statuses': dict(Counter(j['status'] for j in jobs)),
        'periodic_target_statuses': dict(Counter(t['periodic']['status'] for t in targets)),
        'quasistatic_target_statuses': dict(Counter(t['quasistatic']['status'] for t in targets)),
        'periodic_view_statuses': dict(Counter(targets[r['target_id']]['periodic']['status'] for r in roles)),
        'quasistatic_view_statuses': dict(Counter(targets[r['target_id']]['quasistatic']['status'] for r in roles)),
        'integer_candidate_exponents': sum(len(t[lane]['integer_exponents']) for t in targets for lane in ['periodic', 'quasistatic'])}
    if any(counts[n] != v for n, v in p['cohort'].items()):
        raise ValueError('whole registered approach cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
        'source_rows_sha256': record.digest(k['rows']), 'source_decisions_sha256': record.digest(k['decisions']),
        'source_energy_families_sha256': record.digest(e['families']), 'jobs': jobs, 'views': views, 'targets': targets, 'roles': roles,
        'units': p['units'], 'limits': p['limits'], **FLAGS}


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
        raise ValueError('exact approach replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
