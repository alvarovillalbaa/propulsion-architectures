"""Exclusive source-bound root-compliance capture, audit and exact replay."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

import elastic
import finite_elements as fe
import source

HERE = Path(__file__).resolve().parent
VERSION = 'ae03/root-compliance/1.0.0'
FILES = ('README.md', 'reference.md', 'protocol.json', 'source-audit.json',
         'source-contract.json', 'development.json', 'source.py', 'elastic.py',
         'finite_elements.py', 'experiment.py', 'tests/unit/test_root.py')


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def exclusive(path, value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(value))
    return source.sha(path)


def checked(freeze):
    if source.sha(HERE / 'freeze.json') != freeze:
        raise ValueError('external freeze differs')
    record = source.load(HERE / 'freeze.json')
    if record['version'] != VERSION or set(record['files']) != set(FILES):
        raise ValueError('frozen closure differs')
    for name, expected in record['files'].items():
        if source.sha(HERE / name) != expected:
            raise ValueError('frozen source drift: ' + name)
    settings = source.load(HERE / 'protocol.json')
    card, section, readings = source.checked()
    if settings['version'] != VERSION or [F(r['prediction']['nu']) for r in readings] != list(map(F, settings['poisson_ratios_exact'])):
        raise ValueError('registered source matrix differs')
    return settings, card, section, readings


def build(freeze):
    settings, card, section, readings = checked(freeze)
    roots = []; thresholds = []; cases = []
    for kappa in settings['support_ratios_exact']:
        try:
            value = elastic.root(kappa, F(settings['root_width_rad_max']), settings['root_bisection_limit'])
            roots.append({**value, **elastic.quantities(value)})
        except Exception as exc:
            roots.append({'kappa_exact': str(F(kappa)), 'retained_failure': type(exc).__name__ + ':' + str(exc)})
    for kind, values in settings['bias_thresholds'].items():
        for tolerance in values:
            try:
                thresholds.append(elastic.threshold(kind, tolerance))
            except Exception as exc:
                thresholds.append({'kind': kind, 'tolerance_exact': str(F(tolerance)),
                                   'retained_failure': type(exc).__name__ + ':' + str(exc)})
    for reading in readings:
        for root in roots:
            try:
                cases.append(elastic.physical_case(card, section, reading, root))
            except Exception as exc:
                cases.append({'nu_exact': reading['prediction']['nu'], 'kappa_exact': root['kappa_exact'],
                              'retained_failure': type(exc).__name__ + ':' + str(exc)})
        cases.append(elastic.physical_case(card, section, reading))
    checked(freeze)
    failed = any('retained_failure' in row for group in [roots, thresholds, cases] for row in group)
    return {'version': VERSION, 'freeze_sha256': freeze, 'status': 'FAIL' if failed else 'PASS',
            'roots': roots, 'bias_thresholds': thresholds, 'cases': cases,
            'source_contract_sha256': source.sha(HERE / 'source-contract.json'),
            'new_measurements': 0, 'new_untouched_holdout': False,
            'material_parameters_identified': False, 'physical_validation': False,
            'rotor_qualification': False, 'operating_authority': 'none',
            'prospective_static_readouts_are_model_generated': True}


def audit(freeze, first_hash):
    settings, card, section, readings = checked(freeze)
    path = HERE / 'results/study.json'
    if source.sha(path) != first_hash:
        raise ValueError('external first-study hash differs')
    report = source.load(path)
    if report != build(freeze):
        raise ValueError('complete shared-kernel reconstruction differs')
    results = []; failures = []; exact_counts = static_checks = inverse_checks = 0
    for record in report['roots']:
        kappa = F(record['kappa_exact'])
        try:
            continuum = source.I(*record['z_exact']).square()
            meshes = []
            for elements in settings['finite_element_meshes']:
                row = fe.first(kappa, elements, F(settings['finite_element_eigenvalue_bracket_radius']))
                value = source.I(*row['lambda_exact'])
                gap = (value / continuum).sqrt() - 1
                row['frequency_relative_to_continuum_gap'] = gap.dump()
                meshes.append(row); exact_counts += 2
            fine = source.I(*meshes[-1]['frequency_relative_to_continuum_gap'])
            if fine.hi > F(settings['finite_element_frequency_upper_relative_gap_max']):
                raise ValueError('registered finite-element frequency gap exceeded')
            static = fe.static_compliance(kappa, settings['static_exact_mesh'])
            if static != 1 + 1 / kappa:
                raise ValueError('exact static finite-element compliance differs')
            static_checks += 1
            signature = source.I(*record['static_signature_S'])
            midpoint = float((F(signature.lo) + F(signature.hi)) / 2)
            inverse = fe.invert_signature(midpoint)
            relative = abs(inverse / float(kappa) - 1)
            if relative > float(F(settings['float_inverse_relative_error_max'])):
                raise ValueError('prospective float readout roundtrip exceeded tolerance')
            inverse_checks += 1
            results.append({'kappa_exact': str(kappa), 'finite_elements': meshes,
                            'static_compliance_exact': str(static),
                            'prospective_float_inverse_kappa': inverse,
                            'prospective_float_inverse_relative_error': relative})
        except Exception as exc:
            failures.append({'kappa_exact': str(kappa), 'retained_failure': type(exc).__name__ + ':' + str(exc)})
    checked(freeze)
    return {'version': VERSION, 'freeze_sha256': freeze, 'study_sha256': first_hash,
            'status': 'PASS' if not failures and report['status'] == 'PASS' else 'FAIL',
            'results': results, 'failures': failures, 'complete_source_cases_reconstructed': len(report['cases']),
            'finite_element_mesh_solves': sum(len(r['finite_elements']) for r in results),
            'exact_rational_inertia_endpoint_counts': exact_counts,
            'exact_static_FE_checks': static_checks, 'prospective_float_inverse_checks': inverse_checks,
            'finite_element_kernel_imports_primary_trig': False,
            'shared_source_and_written_rod_model': True, 'physical_validation': False,
            'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['seal', 'capture', 'audit', 'replay', 'audit-replay'])
    for name in ['freeze', 'study', 'audit']:
        parser.add_argument('--' + name + '-sha256')
    args = parser.parse_args()
    if args.action == 'seal':
        if (HERE / 'results').exists():
            raise ValueError('source outcome already exists')
        source.checked()
        print(exclusive(HERE / 'freeze.json', {'version': VERSION,
                        'files': {name: source.sha(HERE / name) for name in FILES}}))
        return
    settings, *_ = checked(args.freeze_sha256)
    is_audit = args.action in ['audit', 'audit-replay']; replay = args.action in ['replay', 'audit-replay']
    path = HERE / 'results' / ('independent.json' if is_audit else 'study.json')
    if not replay:
        exclusive(HERE / 'results' / ('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),
                  {'action': args.action, 'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256})
    result = audit(args.freeze_sha256, args.study_sha256) if is_audit else build(args.freeze_sha256)
    raw = encoded(result)
    if len(raw) > settings['maximum_report_bytes']:
        raise ValueError('registered output byte cap exceeded')
    if replay:
        if source.sha(path) != (args.audit_sha256 if is_audit else args.study_sha256) or path.read_bytes() != raw:
            raise ValueError('exact-byte replay differs')
    else:
        exclusive(path, result)
    print(json.dumps({'status': result['status'], 'sha256': source.sha(path), 'bytes': len(raw)}))
    if not replay and result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()

