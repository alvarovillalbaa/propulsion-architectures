"""Capture or replay the fixed-spin intermittent mass-damping study."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import ceil, isqrt
from pathlib import Path

from audit import audit

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = 'successors/variable-damping-v1/results/study.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def write(path, value):
    with path.open('xb') as stream:
        stream.write(encoded(value))


def load_inputs(pin):
    path = HERE/'freeze.json'
    if digest(path) != pin:
        raise ValueError('freeze digest mismatch')
    freeze = json.loads(path.read_bytes())
    for name, expected in freeze['files_sha256'].items():
        if digest(HERE/name) != expected:
            raise ValueError(f'frozen file mismatch: {name}')
    protocol = json.loads((HERE/'protocol.json').read_bytes())
    parent_pin = protocol['parent_study_sha256']
    if freeze['version'] != protocol['version'] or freeze['parent_files_sha256'] != {SOURCE: parent_pin}:
        raise ValueError('frozen protocol or parent mismatch')
    if digest(OWNER/SOURCE) != parent_pin:
        raise ValueError('parent study digest mismatch')
    return protocol, json.loads((OWNER/SOURCE).read_bytes())


def contraction(peak, window, share, frequency, constants):
    dose = peak * window * share
    width = window + Fraction(constants['pi_upper'])/frequency
    comparison = 1 + Fraction(constants['reciprocal_sqrt_two_upper'])*dose
    loss = 2*dose**3 / (3*(peak*width*comparison)**2)
    if not 0 < loss < 1:
        raise ValueError('loss outside the unit interval')
    return {'dose_fraction': str(share), 'dose_lower': str(dose), 'loss_fraction_lower': str(loss)}


def study(protocol, parent, pin):
    window = Fraction(protocol['window_s'])
    constants = protocol['exact_arithmetic']
    scale = 1 << constants['frequency_lower_dyadic_bits']
    shares = list(map(Fraction, protocol['integrated_floor_fractions_of_peak_times_window']))
    families = []
    for source in parent['families']:
        op = parent['operators'][source['operator_id']]
        peak = Fraction(source['alpha_interval_s_minus1'][1])
        l_squared = Fraction(op['L_s_minus2'])
        frequency = Fraction(isqrt((l_squared.numerator*scale**2)//l_squared.denominator), scale)
        if Fraction(source['tau_interval_s'][1]) > 0:
            state = 'nonzero_material_viscosity'
        elif peak == 0:
            state = 'mass_only_no_damping'
        else:
            state = 'mass_only_positive'
        families.append({'family_id': source['family_id'], 'operator_id': op['operator_id'], 'status': state,
                         'parent_status': source['status'], 'upper_rate_s_minus1': str(peak),
                         'frequency_lower_s_minus1': str(frequency),
                         'scenarios': [contraction(peak, window, share, frequency, constants) for share in shares]
                                      if state == 'mass_only_positive' else []})
    views = [{**row, 'intermittent_status': families[row['family_id']]['status']} for row in parent['views']]
    targets = []
    for row in parent['target_roles']:
        family = families[row['family_id']]
        logarithm = Fraction(constants['ln_two_upper'])*row['target_power']
        candidates = []
        for scenario in family['scenarios']:
            windows = ceil(logarithm / Fraction(scenario['loss_fraction_lower']))
            candidates.append({'dose_fraction': scenario['dose_fraction'], 'sufficient_windows': windows,
                               'sufficient_time_s': str(windows*window)})
        targets.append({'view_role_id': row['view_role_id'], 'family_id': row['family_id'],
                        'target_power': row['target_power'], 'energy_fraction': row['energy_fraction'],
                        'parent_status': row['status'], 'parent_horizon_s': row['horizon_s'],
                        'intermittent_status': family['status'], 'scenarios': candidates})
    counts = {'families': len(families), 'views': len(views), 'parent_targets': len(targets)}
    counts.update({name+'_families': count for name, count in Counter(row['status'] for row in families).items()})
    if counts != protocol['cohort']:
        raise ValueError(f'incomplete source cohort: {counts}')
    counts['certified_scenario_targets'] = sum(len(row['scenarios']) for row in targets)
    counts['certified_scenario_families'] = sum(len(row['scenarios']) for row in families)
    return {'status': 'PASS', 'version': protocol['version'], 'freeze_sha256': pin,
            'parent_study_sha256': protocol['parent_study_sha256'], 'counts': counts,
            'window_s': protocol['window_s'], 'families': families, 'views': views, 'target_roles': targets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True)
    args = parser.parse_args()
    protocol, parent = load_inputs(args.freeze_sha256)
    directory = HERE/'results'
    if args.action == 'capture':
        directory.mkdir()
        write(directory/'first-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = study(protocol, parent, args.freeze_sha256)
    paths = {name: directory/(name+'.json') for name in ('study', 'audit')}
    if args.action == 'capture':
        write(paths['study'], result)
    elif paths['study'].read_bytes() != encoded(result):
        raise ValueError('study differs from the first outcome')
    check = audit(protocol, parent, result)
    if args.action == 'capture':
        write(paths['audit'], check)
    elif paths['audit'].read_bytes() != encoded(check):
        raise ValueError('audit differs from the first outcome')
    print(json.dumps({'status': 'PASS', 'counts': result['counts'],
                      **{name+'_sha256': digest(path) for name, path in paths.items()}}, sort_keys=True))


if __name__ == '__main__':
    main()
