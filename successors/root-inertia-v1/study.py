"""Exclusive first continuum/FE/inverse capture and exact offline replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import common
import finite_elements as fe
import kernel
import numeric


def run(protocol, inputs, freeze):
    began = time.monotonic(); rows = []; statics = []; errors = []
    for k in map(Q, inputs['support_ratios_exact']):
        static = fe.static(k, protocol['static_control_mesh'])
        if static != 1+1/k:
            raise ValueError('exact static FE series-compliance control')
        statics.append({'kappa_exact': str(k), 'tip_compliance_exact': str(static)})
        base = None
        for mu in map(Q, inputs['root_inertia_ratios_exact']):
            identity = {'kappa_exact': str(k), 'mu_exact': str(mu)}
            try:
                modes = []
                for index in range(protocol['modes_per_case']):
                    record = numeric.root(k, mu, index, protocol)
                    modes.append(dict(record, **kernel.quantities(record, mu)))
                if mu == 0:
                    base = numeric.I(*modes[0]['beta_exact'])
                if base is None:
                    raise ValueError('massless baseline unavailable')
                first = numeric.I(*modes[0]['beta_exact']); solves = []
                for record in modes:
                    previous_upper = None
                    for n in protocol['finite_element_meshes']:
                        solved = fe.mode(k, mu, n, record['mode_index'], Q(protocol['FE_eigenvalue_radius_exact']))
                        lam = numeric.I(*solved['lambda_exact']); beta = numeric.I(*record['beta_exact'])
                        gap = lam.sqrt()/beta-1
                        if lam.hi < beta.square().lo or previous_upper is not None and lam.lo > previous_upper:
                            raise ValueError('FE/continuum or nested-mesh contradiction')
                        previous_upper = lam.hi
                        if n == protocol['finite_element_meshes'][-1] and gap.hi > Q(protocol['FE_finest_frequency_relative_gap_max_exact']):
                            raise ValueError('finest FE frequency gate failed')
                        solves.append(dict(solved, frequency_gap=gap.dump()))
                rows.append(dict(identity, status='PASS', modes=modes, FE=solves,
                            static_shape_exact=str(1+1/k), frequency_over_massless_same_support=(numeric.I(1) if mu == 0 else first/base).dump(),
                            massless_pair_inverse=kernel.inverse_pair(first, k, protocol),
                            alternatives=[kernel.alternative(first, k, alpha, inputs) for alpha in map(Q, inputs['alternative_support_factors_exact'])]))
            except ValueError as exc:
                rows.append(dict(identity, status='ERROR', error=str(exc))); errors.append(dict(identity, error=str(exc)))
            if time.monotonic()-began > protocol['phase_wall_seconds']:
                raise ValueError('300s primary phase cap')
    return {'version': common.VERSION, 'status': 'PASS' if not errors else 'FAIL', 'freeze_sha256': freeze,
            'source_binding_sha256': common.sha(common.HERE/'source-binding.json'), 'rows': rows, 'statics': statics, 'errors': errors,
            'counts': {'forward_cases': len(rows), 'continuum_modes': sum(len(r.get('modes', [])) for r in rows),
                       'FE_modes': sum(len(r.get('FE', [])) for r in rows), 'ambiguity_witnesses': sum(len(r.get('alternatives', [])) for r in rows),
                       'massless_inverse_statuses': dict(Counter(r['massless_pair_inverse']['status'] for r in rows if r['status'] == 'PASS'))},
            'new_measurements': 0, 'new_untouched_holdout': False, 'material_parameters_identified': False,
            'physical_validation': False, 'rotor_qualification': False, 'operating_authority': 'none',
            'readouts_are_model_generated': True, 'source_outcomes_changed': False}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    protocol = common.checked(args.freeze_sha256); path = common.HERE/'results/study.json'
    if args.mode == 'capture' and path.exists():
        raise ValueError('preserve first capture')
    if args.mode == 'replay' and common.sha(path) != args.study_sha256:
        raise ValueError('external study mismatch')
    result = run(protocol, common.load(common.HERE/'inputs.json'), args.freeze_sha256)
    if args.mode == 'capture':
        common.write(path, result)
    elif common.encoded(result) != path.read_bytes():
        raise ValueError('exact replay mismatch')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': common.sha(path)})
    if result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
