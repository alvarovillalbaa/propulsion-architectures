"""Separate whole-cohort source, coercivity, initial-energy and time audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import independent
import record


def evaluate(s, pin, study_sha, p):
    k, e, b = record.parents()
    old = record.load(record.OWNER/'successors/kelvin-bending-v1/protocol.json')
    if p['amplitude_budgets'] != old['relative_energy_error_budgets']:
        raise ValueError('secondary unchanged budget cohort')
    witness_count = sum(independent.family_witnesses(f, e['operators'][f['operator_id']]) for f in e['families'])
    family_lookup = {(f['operator_id'], f['mass_card'], f['material_card']): f for f in e['families']}
    jobs, views, lookup = [], [], {}
    for row in k['rows']:
        key = (row['operator_id'], Q(row['forcing_squared_s_minus2']), row['mass_card'], row['material_card'])
        f = family_lookup[(key[0], key[2], key[3])]
        op = e['operators'][key[0]]
        if Q(row['continuum_squared_frequency_interval_s_minus2'][0]) != Q(op['L_s_minus2']) or any(row[n] != f[n] for n in ['alpha_interval_s_minus1', 'tau_interval_s']):
            raise ValueError('secondary source operator/parameter join')
        raw = row['worst_squared_error_interval']
        upper = None if raw is None else Q(raw[1])
        if key not in lookup:
            lookup[key] = len(jobs)
            jobs.append({'job_id': len(jobs), 'operator_id': key[0], 'forcing_squared_s_minus2': key[1], 'family_id': f['family_id'],
                'steady_squared_norm_upper': upper, **independent.gain(op['L_s_minus2'], key[1], f['alpha_interval_s_minus1'][0],
                    f['tau_interval_s'][0], 1-Q(op['relative_centrifugal_form_upper'])),
                'steady_norm_upper': None if upper is None else independent.norm_upper(upper)})
        if jobs[lookup[key]]['steady_squared_norm_upper'] != upper or row['row_id'] != len(views):
            raise ValueError('secondary complete source deduplication')
        views.append({'parent_row_id': row['row_id'], 'job_id': lookup[key], 'source_row_sha256': record.digest(row),
            **{n: row[n] for n in ['query_id', 'case', 'rpm', 'forcing_order', 'inherited_domain_status']}})
    targets = [{'target_id': 3*j['job_id']+i, 'job_id': j['job_id'], **independent.target(j, e['families'][j['family_id']], budget)}
        for j in jobs for i, budget in enumerate(p['amplitude_budgets'])]
    roles = []
    for i, old in enumerate(k['decisions']):
        view = views[old['row_id']]
        if Q(old['budget']) != Q(p['amplitude_budgets'][i%3]):
            raise ValueError('secondary complete budget join')
        roles.append({'parent_decision_index': i, 'parent_decision_sha256': record.digest(old), 'parent_row_id': old['row_id'],
            'target_id': 3*view['job_id']+i%3, 'parent_status': old['status'], 'inherited_domain_status': old['inherited_domain_status']})
    counts = {'source_views': len(b['views']), 'operator_speed_pairs': len(e['operators']), 'source_parameter_rows': len(views),
        'source_budget_roles': len(roles), 'numeric_jobs': len(jobs), 'unique_target_certificates': len(targets), 'source_energy_families': len(e['families']),
        'job_statuses': dict(Counter(j['status'] for j in jobs)),
        'periodic_target_statuses': dict(Counter(t['periodic']['status'] for t in targets)),
        'quasistatic_target_statuses': dict(Counter(t['quasistatic']['status'] for t in targets)),
        'periodic_view_statuses': dict(Counter(targets[r['target_id']]['periodic']['status'] for r in roles)),
        'quasistatic_view_statuses': dict(Counter(targets[r['target_id']]['quasistatic']['status'] for r in roles)),
        'integer_candidate_exponents': sum(len(t[lane]['integer_exponents']) for t in targets for lane in ['periodic', 'quasistatic'])}
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
        'source_rows_sha256': record.digest(k['rows']), 'source_decisions_sha256': record.digest(k['decisions']),
        'source_energy_families_sha256': record.digest(e['families']), 'jobs': jobs, 'views': views, 'targets': targets, 'roles': roles,
        'units': p['units'], 'limits': p['limits'], 'new_measurements': 0, 'physical_validation': False, 'physical_settling_identified': False,
        'optimal_times_identified': False, 'actual_aerodynamic_load_error_identified': False, 'native_or_consumer_admission': False,
        'source_domains_reclassified': False, 'old_sine_RMS_rewritten': False, 'new_eigenvalue_solve': False, 'spinup_modelled': False,
        'arbitrary_common_forcing_phase': True, 'incremental_initial_rest': True, 'static_amplitude_normalization': True, 'operating_authority': 'none'}
    if record.encoded(expected) != record.encoded(s):
        raise ValueError('secondary complete approach report mismatch')
    if witness_count != 561 or any(counts[n] != v for n, v in p['cohort'].items()):
        raise ValueError('secondary whole registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha, 'counts': counts,
        'inherited_Lyapunov_witnesses_rechecked': witness_count, 'whole_interval_quadratic_minima_rebuilt': len(jobs),
        'candidate_integer_exponents_rebuilt': counts['integer_candidate_exponents'], 'source_view_budget_joins_rebuilt': len(roles),
        'primary_kernel_source_or_study_imported': False, 'shared': 'Strict source I/O,parent data,Fraction and written theory',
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
        raise ValueError('exact independent approach replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
