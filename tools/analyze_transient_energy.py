"""Exact tables and outward displays for the accepted transient certificates."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/transient-energy-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '09ea546202d37fcc26f7c3e1a0b6f4aa361244ce5a23a2811f39644a291d1ae1'
STUDY = '25055991f0a8b5b3ecff41924a9da0eac7336c817d2f13b936124972f8ab8f4e'
AUDIT = '7989cc1bb891df2213b820cf5fad966e03a0374762924764b30a5d1c5353ca5e'


def accepted():
    record.checked(FREEZE)
    for name, pin in [('study.json', STUDY), ('audit.json', AUDIT)]:
        if record.sha(STAGE/'results'/name) != pin:
            raise ValueError('accepted transient result identity')
    s, a = [record.load(STAGE/'results'/n) for n in ['study.json', 'audit.json']]
    if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != STUDY or a['counts'] != s['counts']:
        raise ValueError('accepted transient audit')
    return s, a


def display(x, upper=False):
    q = Q(x)*10**6
    i = q.__ceil__() if upper else q.__floor__()
    return str(i//10**6)+'.'+str(i%10**6).zfill(6)


def table(columns, rows):
    f = io.StringIO(newline='')
    w = csv.DictWriter(f, columns, lineterminator='\n')
    w.writeheader()
    w.writerows(record.pack(rows))
    return f.getvalue().encode()


def analyze():
    s, a = accepted()
    groups = []
    for alpha in record.load(STAGE/'protocol.json')['mass_cards']:
        for tau in record.load(STAGE/'protocol.json')['material_cards']:
            fs = [f for f in s['families'] if f['mass_card'] == alpha['id'] and f['material_card'] == tau['id']]
            ranges = []
            for n in [1, 10, 20]:
                ts = [Q(t['horizon_s']) for f in fs for t in f['targets'] if t['target_power'] == n and t['horizon_s'] is not None]
                ranges.append({'target_power': n, 'minimum_sufficient_horizon_s': str(min(ts)) if ts else None,
                    'maximum_sufficient_horizon_s': str(max(ts)) if ts else None,
                    'horizon_range_display_s': [display(min(ts)), display(max(ts), True)] if ts else None})
            groups.append({'mass_card': alpha['id'], 'material_card': tau['id'], 'operator_families': len(fs),
                'uniform_decay_families': sum(f['status'] == 'UNIFORM_EXPONENTIAL_ENERGY_DECAY' for f in fs), 'horizons': ranges})
    families, candidates, targets = [], [], []
    for f in s['families']:
        families.append({k: f[k] for k in ['family_id', 'operator_id', 'mass_card', 'material_card', 'status',
            'pure_bending_mass_lower_s_minus2', 'velocity_damping_lower_s_minus1', 'damping_to_stiffness_upper_s']})
        families[-1].update(root_lower=f['spectral_root_interval_s_minus1'][0], root_upper=f['spectral_root_interval_s_minus1'][1])
        for i, c in enumerate(f['candidates']):
            row = {'family_id': f['family_id'], 'candidate_index': i, **{k: c[k] for k in [
                'mix', 'epsilon_s_minus1', 'lyapunov_lower', 'lyapunov_upper', 'energy_prefactor', 'energy_rate_s_minus1',
                'dissipation_margin_s_minus1', 'prefactor_binary_ceiling_power']}}
            row.update({'horizon_2_minus'+str(t['target_power'])+'_s': t['horizon_s'] for t in c['targets']})
            candidates.append(row)
    for t in s['target_roles']:
        v = s['views'][t['view_role_id']]
        f = s['families'][t['family_id']]
        targets.append({**{k: v[k] for k in ['source_view_index', 'case', 'rpm', 'operator_id', 'inherited_domain_status']},
            'mass_card': f['mass_card'], 'material_card': f['material_card'], **t})
    bodies = {}
    for name, rows, cols in [('operators', s['operators'], list(s['operators'][0])), ('families', families, list(families[0])),
            ('candidates', candidates, list(candidates[0])), ('targets', targets, list(targets[0]))]:
        bodies['transient-energy-'+name+'.csv'] = table(cols, rows)
    metadata = {}
    for name, raw in bodies.items():
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        metadata[name] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(rows), 'cells': sum(len(x) for x in rows)}
    lineage = {'version': record.VERSION, 'bindings': [{'path': 'successors/'+stage+'/'+n, 'sha256': pin}
        for stage, pins in record.PINS.items() for n, pin in pins.items()], 'new_measurements': 0, 'physical_validation': False}
    for binding in lineage['bindings']:
        assert record.sha(record.child(OWNER, binding['path'])) == binding['sha256']
    summary = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': s['counts'], 'groups': groups, 'CSV': metadata,
        'selected_mix_counts_unique_family_targets': dict(Counter(str(f['candidates'][t['candidate_index']]['mix'])
            for f in s['families'] for t in f['targets'] if t['candidate_index'] is not None)),
        'selected_horizons_strictly_increase_with_target_power': all(all(Q(x['horizon_s']) < Q(y['horizon_s'])
            for x, y in zip(f['targets'], f['targets'][1:])) for f in s['families'] if f['candidates']),
        'all_time_statement': 'For each nonzero initial energy and every real t>=T,total homogeneous transient energy is strictly below the target fraction of its initial value.',
        'range_semantics': 'Ranges are minima/maxima of conservative sufficient horizons across source operators,not uncertainty intervals or actual minimum settling times.',
        'Fubini_geometry_reconstructions': a['Fubini_geometry_reconstructions'], 'physical_validation': False,
        'initial_energy_or_forcing_normalization_identified': False, 'native_or_consumer_admission': False}
    return summary, bodies, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, bodies, lineage = analyze()
    bodies.update({'transient-energy-analysis.json': record.encoded(summary), 'transient-energy-lineage.json': record.encoded(lineage)})
    for name, raw in bodies.items():
        path = OUT/name
        if args.check:
            assert path.read_bytes() == raw, name
        else:
            with path.open('xb') as f:
                f.write(raw)
    print(record.encoded({'status': 'PASS', 'counts': summary['counts'], 'CSV': summary['CSV'],
        'selected_mixes': summary['selected_mix_counts_unique_family_targets']}).decode(), end='')
