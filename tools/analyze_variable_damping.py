"""Complete common-witness, view and history-uniform energy-target tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/variable-damping-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'af2d51e9f954981f44166e83a43ea761fa27015e8d49f5033cb96d63377a33d2'
STUDY = '781240a2146dec227c4d88b20a6fc75e2928a357bd50612abe0deaf0407ab0b3'
AUDIT = '477f4892a478680e77081c96a0fd4fbef4411de4f4448531484a7904e47442dd'


def decimal(x, upper):
    x = Q(x)*10**6
    n = x.numerator//x.denominator
    if upper and n < x:
        n += 1
    return str(n//10**6)+'.'+str(n%10**6).zfill(6)


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s, audit = [record.load(STAGE/n) for n in ['results/study.json', 'results/audit.json']]
    assert s['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY and s['counts'] == audit['counts']
    old, kelvin = record.parents()
    families, candidates = [], []
    for f in s['families']:
        row = {k: f[k] for k in ['family_id', 'operator_id', 'mass_card', 'material_card', 'source_constant_family_sha256',
            'source_constant_status', 'status', 'pure_bending_mass_lower_s_minus2', 'velocity_damping_lower_s_minus1',
            'reference_damping_to_stiffness_upper_s', 'maximum_damping_to_stiffness_upper_s',
            'damping_spread_to_stiffness_upper_s', 'relative_spread_to_actual_damping_upper', 'cross_form_product_upper_s']}
        for key in ['alpha_interval_s_minus1', 'tau_interval_s', 'spectral_root_interval_s_minus1']:
            row[key+'_lower'], row[key+'_upper'] = f[key]
        families.append(row)
        for j, c in enumerate(f['candidates']):
            flat = {'family_id': f['family_id'], 'candidate_index': j, **{k: c[k] for k in ['mix', 'epsilon_s_minus1',
                'lyapunov_lower', 'lyapunov_upper', 'energy_prefactor', 'energy_rate_s_minus1', 'discriminant_s_minus2',
                'dissipation_numerator_s_minus2', 'dissipation_matrix_determinant_lower_s_minus2', 'prefactor_binary_ceiling_power']}}
            for key in ['discriminant_root_interval_s_minus1', 'dissipation_coefficient_interval_s_minus1']:
                flat[key+'_lower'], flat[key+'_upper'] = c[key]
            for t in c['targets']:
                flat['target_'+str(t['target_power'])+'_integer_exponent'] = t['integer_exponent']
                flat['target_'+str(t['target_power'])+'_horizon_s'] = t['horizon_s']
            candidates.append(flat)
    tables = {'variable-damping-families.csv': families, 'variable-damping-candidates.csv': candidates,
        'variable-damping-views.csv': s['views'], 'variable-damping-targets.csv': s['target_roles']}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    groups = []
    for alpha in p['mass_cards']:
        for tau in p['material_cards']:
            selected = [f for f in s['families'] if f['mass_card'] == alpha['id'] and f['material_card'] == tau['id']]
            times = [Q(f['targets'][1]['horizon_s']) for f in selected if f['targets'][1]['horizon_s'] is not None]
            groups.append({'mass_card': alpha['id'], 'material_card': tau['id'], 'families': len(selected),
                'statuses': dict(Counter(f['status'] for f in selected)), 'display_energy_target_power': 10,
                'sufficient_horizon_range_s': [str(min(times)), str(max(times))] if times else None,
                'horizon_range_out6_s': [decimal(min(times), False), decimal(max(times), True)] if times else None})
    domain_counts = dict(Counter(v['inherited_domain_status'] for v in s['views'] if v['status'] == 'UNIFORM_ARBITRARY_DAMPING_HISTORY_ENERGY_DECAY'))
    lineage = {'status': 'PASS', 'parent_pins': record.PINS, 'source_binding_sha256': record.sha(STAGE/'source-binding.json'),
        'source_binding_files': len(record.load(STAGE/'source-binding.json')['owner_files']),
        **{k: s[k] for k in ['source_operators_sha256', 'source_constant_families_sha256', 'source_constant_views_sha256',
            'source_constant_targets_sha256', 'source_kelvin_rows_sha256', 'source_kelvin_decisions_sha256']},
        'source_geometry_or_spectral_bounds_recomputed': False, 'physical_validation': False, 'old_results_or_domains_reclassified': False}
    result = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'parameter_groups': groups, 'decaying_view_domain_labels': domain_counts,
        'CSV': {name: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[name]),
            'cells': sum(len(r) for r in tables[name])} for name, raw in payloads.items()},
        'arbitrary_measurable_damping_histories': True, 'damping_rate_or_dwell_bound_required': False,
        'old_forced_phasor_guarantees_transferred': False, 'fixed_spin': True, 'physical_validation': False,
        'optimal_horizon_identified': False, 'material_damping_identified': False, 'limits': p['limits']}
    return result, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, payloads, lineage = analyze()
    payloads.update({'variable-damping-analysis.json': record.encoded(result), 'variable-damping-lineage.json': record.encoded(lineage)})
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({k: result[k] for k in ['status', 'counts', 'parameter_groups', 'decaying_view_domain_labels', 'CSV']}).decode(), end='')
