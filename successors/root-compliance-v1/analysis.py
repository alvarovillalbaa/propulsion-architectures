"""Postcapture dimensional readback, claim refusals and descriptive tables."""
import argparse
import copy
import csv
from fractions import Fraction as F
import io
import json

import experiment as exp
import source

FREEZE = '5dc69c01e1ced3e6158466e679906fd423d40a3a81e5bebf5705aa5fe6facf4f'
STUDY = '14b08337156fef5216b658fdb88b769caf9476990224f470360209a93d647e83'
AUDIT = '6e7b132b2fcd96608032f9347fb6de5aafa796c7f43c014ca1f25b104d3bb77b'
OUT = exp.HERE.parents[1] / 'docs/results/2026/11-18'


def contains(box, value):
    return F(box[0]) <= value <= F(box[1])


def midpoint(box):
    return float(sum(map(F, box)) / 2)


def validate(report, audit):
    settings, card, section, readings = exp.checked(FREEZE)
    assert report['version'] == exp.VERSION and report['freeze_sha256'] == FREEZE
    assert report['status'] == audit['status'] == 'PASS'
    assert report['new_measurements'] == 0 and report['new_untouched_holdout'] is False
    for key in ['physical_validation', 'material_parameters_identified', 'rotor_qualification']:
        assert report[key] is False
    assert report['prospective_static_readouts_are_model_generated'] is True
    assert report['operating_authority'] == 'none'
    roots = report['roots']; expected = list(map(F, settings['support_ratios_exact']))
    assert [F(r['kappa_exact']) for r in roots] == expected and len(roots) == 7
    assert len(report['cases']) == 24 and len(report['bias_thresholds']) == 8
    old = {F(r['prediction']['nu']): r for r in readings}
    expected_cases = [(nu, str(k)) for nu in old for k in expected]  # Clamp controls are interleaved below.
    expected_cases = [(nu, k) for nu in old for k in [*map(str, expected), 'CLAMP']]
    actual = [(F(r['nu_exact']), r.get('kappa_exact', 'CLAMP')) for r in report['cases']]
    assert actual == expected_cases
    meshes = {F(r['kappa_exact']): r for r in audit['results']}
    predicates = scales = 0; previous = F(0)
    for r in roots:
        lo, hi = map(F, r['z_exact'])
        assert 0 < lo < hi and hi - lo <= F(settings['root_width_rad_max'])
        assert lo > previous; previous = hi
        assert F(r['endpoint_residuals'][0][1]) < 0 < F(r['endpoint_residuals'][1][0])
        ratio = source.I(*r['frequency_ratio']); squared = source.I(*r['apparent_G_over_true_G'])
        inverse = source.I(*r['G_required_over_parent_G'])
        assert 0 < ratio.lo < ratio.hi < 1 and contains((squared * inverse).dump(), F(1))
        shift = source.I(*r['root_equivalent_log_Q_shift']); assert shift.hi < 0
        assert r['parent_log_Q_budget_status']['0'] == 'EXCEEDS'
        predicates += 7
    for r in report['cases']:
        nu = F(r['nu_exact']); assert r['physical_validation'] is False
        prediction = old[nu]['prediction']; base = source.I(prediction['frequency_lower_exact'], prediction['frequency_upper_exact'])
        if r['support'] == 'PERFECT_CLAMP_LIMIT':
            assert r['frequency_Hz'] == base.dump() and r['frequency_ratio'] == ['1', '1']
            assert r['forward_root_stiffness_Nm_per_rad'] is None
            predicates += 3
            continue
        assert r['support'] == 'FINITE_ROOT_SPRING'
        k = F(r['kappa_exact']); ratio = source.I(*r['frequency_ratio']); r2 = ratio.square()
        assert r['frequency_Hz'] == (base * ratio).dump()
        apparent = (1 + nu) * (source.I(1) / r2) - 1
        inverse_nu = (1 + nu) * r2 - 1
        assert r['apparent_clamped_nu'] == apparent.dump()
        assert r['nu_required_for_parent_frequency'] == inverse_nu.dump()
        assert r['apparent_nu_outside_isotropic_domain'] == (apparent.lo <= -1 or apparent.hi >= F(1, 2))
        stiffness = source.I(*r['forward_root_stiffness_Nm_per_rad'])
        compliance = source.I(*r['static_tip_compliance_rad_per_Nm'])
        assert contains((stiffness * compliance).dump(), k + 1)
        family = source.I(*r['same_frequency_family_root_stiffness_Nm_per_rad'])
        assert contains((family / stiffness * r2).dump(), F(1))
        # Distinct FE eigenvalue and dimensional scaling; parent frequency is not this calculation's input.
        geometry = card['geometry']; material = card['material']
        L = F(geometry['span_m']); rho = F(material['density_kg_m3']); Ip = F(section['Ip_exact'])
        G = F(prediction['G_over_rho_exact']) * rho
        J = source.I(section['J_lower_exact'], section['J_upper_exact'])
        eigen = source.I(*meshes[k]['finite_elements'][-1]['lambda_exact'])
        fe_frequency = (eigen * G * J / (rho * Ip)).sqrt() / (2 * source.arithmetic.pi_bounds() * L)
        gap = source.I(fe_frequency.hi) / F(r['frequency_Hz'][0]) - 1
        assert gap.hi <= F(settings['finite_element_frequency_upper_relative_gap_max'])
        predicates += 9; scales += 1
    assert [(r['kind'], F(r['tolerance_exact'])) for r in report['bias_thresholds']] == [
        (kind, F(e)) for kind, values in settings['bias_thresholds'].items() for e in values]
    for r in report['bias_thresholds']:
        lo, hi = map(F, r['minimum_kappa_enclosure']); assert 0 < lo < hi
        predicates += 1
    return predicates, scales


def table(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader(); writer.writerows(rows)
    parsed = list(csv.DictReader(io.StringIO(stream.getvalue())))
    assert parsed == [{k: str(v) for k, v in row.items()} for row in rows]
    return stream.getvalue().encode(), len(rows) * len(rows[0])


def build():
    assert source.sha(exp.HERE / 'results/study.json') == STUDY
    assert source.sha(exp.HERE / 'results/independent.json') == AUDIT
    report = source.load(exp.HERE / 'results/study.json'); audit = source.load(exp.HERE / 'results/independent.json')
    assert audit['study_sha256'] == STUDY
    predicates, scales = validate(report, audit)
    root_rows = []
    for r in report['roots']:
        row = {'kappa_exact': r['kappa_exact']}
        for name, key in [('z', 'z_exact'), ('frequency_ratio', 'frequency_ratio'),
                          ('apparent_G_ratio', 'apparent_G_over_true_G'),
                          ('log_Q_shift', 'root_equivalent_log_Q_shift'),
                          ('root_log_condition', 'log_kappa_per_log_S_condition')]:
            row[name + '_lower'], row[name + '_upper'] = r[key]
        row.update(Q_budget_0_001=r['parent_log_Q_budget_status']['1/1000'],
                   Q_budget_0_01=r['parent_log_Q_budget_status']['1/100'])
        root_rows.append(row)
    case_rows = []
    for r in report['cases']:
        row = {'nu_exact': r['nu_exact'], 'support': r['support'], 'kappa_exact': r.get('kappa_exact', 'CLAMP')}
        for name, key in [('frequency_Hz', 'frequency_Hz'), ('apparent_nu', 'apparent_clamped_nu'),
                          ('same_frequency_nu', 'nu_required_for_parent_frequency'),
                          ('forward_K_Nm_rad', 'forward_root_stiffness_Nm_per_rad'),
                          ('same_frequency_K_Nm_rad', 'same_frequency_family_root_stiffness_Nm_per_rad'),
                          ('tip_compliance_rad_Nm', 'static_tip_compliance_rad_per_Nm')]:
            row[name + '_lower'], row[name + '_upper'] = r[key] or ['', '']
        row.update(apparent_nu_outside_isotropic=r.get('apparent_nu_outside_isotropic_domain', False), physical_validation=False)
        case_rows.append(row)
    threshold_rows = [{'kind': r['kind'], 'tolerance_exact': r['tolerance_exact'],
        'minimum_kappa_lower': r['minimum_kappa_enclosure'][0],
        'minimum_kappa_upper': r['minimum_kappa_enclosure'][1]} for r in report['bias_thresholds']]
    tables = [table(rows) for rows in [root_rows, case_rows, threshold_rows]]
    summary = {'version': exp.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY,
        'independent_sha256': AUDIT, 'status': 'PASS', 'roots': 7, 'stationary_cases': 24,
        'continuous_bias_thresholds': 8, 'finite_element_mesh_solves': 28,
        'exact_rational_inertia_endpoint_counts': 56, 'exact_static_FE_checks': 7,
        'prospective_float_inverse_checks': 7, 'independent_dimensional_frequency_checks': scales,
        'grouped_readback_predicates': predicates, 'CSV_fields_read_back': sum(n for _, n in tables),
        'finite_element_upper_frequency_relative_gap_max': max(float(r['finite_elements'][-1]['frequency_relative_to_continuum_gap'][1]) for r in audit['results']),
        'apparent_nu_outside_isotropic_cases': sum(r.get('apparent_nu_outside_isotropic_domain', False) for r in report['cases']),
        'support_summary': [{'kappa_exact': r['kappa_exact'], 'frequency_ratio': midpoint(r['frequency_ratio']),
            'apparent_G_ratio': midpoint(r['apparent_G_over_true_G']),
            'root_log_condition': midpoint(r['log_kappa_per_log_S_condition']),
            'parent_log_Q_budget_status': r['parent_log_Q_budget_status']} for r in report['roots']],
        'bias_threshold_summary': [{'kind': r['kind'], 'tolerance_exact': r['tolerance_exact'],
            'minimum_kappa': midpoint(r['minimum_kappa_enclosure'])} for r in report['bias_thresholds']],
        'new_measurements': 0, 'new_untouched_holdout': False, 'material_parameters_identified': False,
        'physical_validation': False, 'rotor_qualification': False, 'operating_authority': 'none',
        'prospective_static_readouts_are_model_generated': True,
        'native_full_replay_verified': False,
        'native_limit': 'Original pilot/main replay and full verifier refuse an already-existing unfrozen analysis helper. All 23 original bindings are unchanged; no guard bypass or helper relocation.'}
    return summary, [data for data, _ in tables], report, audit


def refusals(report, audit):
    mutations = [lambda r: r['roots'].pop(), lambda r: r['cases'].__setitem__(0, copy.deepcopy(r['cases'][1])),
        lambda r: r.__setitem__('physical_validation', True),
        lambda r: r.__setitem__('material_parameters_identified', True),
        lambda r: r.__setitem__('prospective_static_readouts_are_model_generated', False),
        lambda r: r['roots'][0].__setitem__('kappa_exact', '-1'),
        lambda r: r['cases'][0].__setitem__('frequency_Hz', ['1', '1']),
        lambda r: r['roots'][0].__setitem__('z_exact', ['0', '1']),
        lambda r: r['cases'][0].__setitem__('forward_root_stiffness_Nm_per_rad', ['0', '0']),
        lambda r: r['cases'][0].__setitem__('nu_required_for_parent_frequency', ['0', '0'])]
    for mutate in mutations:
        forged = copy.deepcopy(report); mutate(forged)
        try:
            validate(forged, audit)
        except (AssertionError, ValueError, KeyError):
            continue
        raise ValueError('forged source or physical claim admitted')
    return len(mutations)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true')
    parser.add_argument('--refusals', action='store_true'); args = parser.parse_args()
    summary, tables, report, audit = build()
    if args.refusals:
        print(json.dumps({'status': 'PASS', 'in_memory_claim_refusals': refusals(report, audit)})); return
    payloads = [('root-compliance-analysis.json', exp.encoded(summary)),
        *zip(['root-compliance-support.csv', 'root-compliance-cases.csv', 'root-compliance-thresholds.csv'], tables)]
    for name, data in payloads:
        path = OUT / name
        if args.check:
            assert path.read_bytes() == data
        else:
            with path.open('xb') as stream:
                stream.write(data)
    print(json.dumps(summary))


if __name__ == '__main__':
    main()

