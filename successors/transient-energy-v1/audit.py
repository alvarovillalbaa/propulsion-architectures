"""Separate full-source/form/root/certificate reconstruction, without primary import."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import independent
import record


def evaluate(s, pin, study_sha, p):
    k, b = record.parents()
    old = record.load(record.OWNER/'successors/kelvin-bending-v1/protocol.json')
    if p['mass_cards'] != old['mass_cards'] or p['material_cards'] != old['material_cards']:
        raise ValueError('secondary unchanged parameter cards')
    operators, families = [], []
    traces = 0
    for op in b['operators']:
        kop = k['operators'][op['operator_id']]
        card = next(c['card'] for c in b['cards'] if c['card']['card_id'] == op['card_id'])
        trace = independent.centrifugal_fubini(card)
        traces += 1
        z = Q(op['Omega_squared_s_minus2'])*trace
        if trace != Q(kop['centrifugal_trace_s2']) or z/(1+z) != Q(kop['relative_centrifugal_form_upper']):
            raise ValueError('secondary Fubini geometry')
        zero = [o for o in b['operators'] if o['card_id'] == op['card_id'] and o['rpm'] == 0]
        if len(zero) != 1 or any(op[n] != kop[n] for n in ['operator_id', 'card_id', 'rpm', 'Omega_squared_s_minus2']):
            raise ValueError('secondary source operator join')
        L, L0 = [Q(o['continuum_squared_frequency_interval_s_minus2'][0]) for o in [op, zero[0]]]
        operators.append({'operator_id': op['operator_id'], 'card_id': op['card_id'], 'rpm': op['rpm'],
            'L_s_minus2': L, 'L0_s_minus2': L0, 'relative_centrifugal_form_upper': z/(1+z),
            'source_spectrum_sha256': record.digest(op), 'source_material_operator_sha256': record.digest(kop)})
        for a in p['mass_cards']:
            for t in p['material_cards']:
                f = independent.rebuild(L, L0, z/(1+z), a['alpha_interval_s_minus1'], t['tau_interval_s'],
                    p['lyapunov_mixes'], p['energy_fraction_powers'])
                families.append({'family_id': len(families), 'operator_id': op['operator_id'], 'mass_card': a['id'],
                    'material_card': t['id'], 'alpha_interval_s_minus1': a['alpha_interval_s_minus1'],
                    'tau_interval_s': t['tau_interval_s'], **f})
    views, targets = [], []
    for i, v in enumerate(b['views']):
        for f in families:
            if v['operator_id'] == f['operator_id']:
                view = {'view_role_id': len(views), 'source_view_index': i, 'source_view_sha256': record.digest(v),
                    **v, 'family_id': f['family_id'], 'status': f['status']}
                views.append(view)
                targets.extend({'view_role_id': view['view_role_id'], 'family_id': f['family_id'], **t} for t in f['targets'])
    counts = {'source_views': len(b['views']), 'operator_speed_pairs': len(operators), 'parameter_rectangles': len(p['mass_cards'])*len(p['material_cards']),
        'operator_families': len(families), 'view_parameter_roles': len(views), 'energy_target_roles': len(targets),
        'lyapunov_candidates': sum(len(f['candidates']) for f in families),
        'candidate_target_certificates': sum(len(c['targets']) for f in families for c in f['candidates']),
        'family_statuses': dict(Counter(f['status'] for f in families)), 'view_statuses': dict(Counter(v['status'] for v in views)),
        'target_statuses': dict(Counter(t['status'] for t in targets)), 'source_kelvin_rows_retained': len(k['rows']),
        'source_kelvin_decisions_retained': len(k['decisions'])}
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'source_views_sha256': record.digest(b['views']), 'source_kelvin_rows_sha256': record.digest(k['rows']),
        'source_kelvin_decisions_sha256': record.digest(k['decisions']), 'counts': counts, 'operators': operators,
        'families': families, 'views': views, 'target_roles': targets, 'units': p['units'], 'limits': p['limits'],
        'new_measurements': 0, 'operating_authority': 'none', **{n: False for n in [
            'physical_validation', 'material_damping_identified', 'actual_initial_energy_identified',
            'actual_forced_settling_time_identified', 'optimal_horizon_identified', 'native_or_consumer_admission',
            'source_domains_reclassified', 'new_eigenvalue_solve', 'formal_proof_checker', 'spinup_modelled']}}
    if record.encoded(expected) != record.encoded(s):
        raise ValueError('secondary complete scientific report mismatch')
    if any(counts[n] != v for n, v in p['cohort'].items()):
        raise ValueError('secondary registered cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha, 'counts': counts,
        'Fubini_geometry_reconstructions': traces, 'distinct_source_112bit_root_checks': len(operators),
        'Lyapunov_certificates_rebuilt': counts['lyapunov_candidates'], 'candidate_horizons_rebuilt': counts['candidate_target_certificates'],
        'view_target_joins_rebuilt': len(targets), 'primary_kernel_source_or_study_imported': False,
        'source_Fraction_written_theory_shared': True, 'physical_validation': False, 'formal_proof_checker': False}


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
    r = evaluate(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256, p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, r)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(r):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': r['counts']}, sort_keys=True))
