"""Postcapture root-inertia tables; no new spectral or material fitting."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'
STAGE = OWNER/'successors/root-inertia-v1'
sys.path.insert(0, str(STAGE)); import common
FREEZE = '6bd5e543f451a88fb1c38a9e10aa0395cec6b6b54fe385ac990590ff68e02fec'
STUDY = 'e1e5b0088cb4ca6d5ed7edfb5fb48c1f322d31740a238accef457c0dc421c34a'
AUDIT = '96ff1ef69e404adcd0b0ae58ce9836d5e6a31b74d6acf36235a1e35b9aadc3d4'


def csv_bytes(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()


def interval(row, label, pair):
    row[label+'_lower_exact'] = '' if pair is None else pair[0]
    row[label+'_upper_exact'] = '' if pair is None else pair[1]


def outward(values, places=6):
    lo, hi = map(Q, values); scale = 10**places
    low = lo.numerator*scale//lo.denominator; high = -((-hi.numerator*scale)//hi.denominator)
    def decimal(integer):
        sign = '-' if integer < 0 else ''; integer = abs(integer)
        return sign+str(integer//scale)+'.'+str(integer % scale).zfill(places)
    return [decimal(low), decimal(high)]


def analyze():
    common.checked(FREEZE)
    assert common.sha(STAGE/'results/study.json') == STUDY and common.sha(STAGE/'results/audit.json') == AUDIT
    study = common.load(STAGE/'results/study.json'); audit = common.load(STAGE/'results/audit.json')
    assert study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY
    cases = []; modes = []; elements = []; alternatives = []; summary = []
    for raw in study['rows']:
        identity = {'kappa_exact': raw['kappa_exact'], 'mu_exact': raw['mu_exact']}
        inv = raw['massless_pair_inverse']
        row = dict(identity, status=raw['status'], static_shape_exact=raw['static_shape_exact'], massless_inverse_status=inv['status'])
        interval(row, 'frequency_over_massless_same_support', raw['frequency_over_massless_same_support'])
        interval(row, 'static_frequency_signature', inv['signature']); interval(row, 'massless_inverse_G_over_true', inv['inferred_G_over_true'])
        cases.append(row)
        for mode in raw['modes']:
            row = dict(identity, mode_index=mode['mode_index'])
            for label in ('beta_exact', 'rod_modal_mass_shape', 'root_modal_mass_fraction', 'frequency_over_perfect_clamp_same_mode', 'apparent_clamped_G_over_true'):
                interval(row, label, mode[label])
            modes.append(row)
        for result in raw['FE']:
            row = dict(identity, mode_index=result['mode_index'], elements=result['elements'], inertia_count_lower=result['exact_inertia_counts'][0], inertia_count_upper=result['exact_inertia_counts'][1])
            interval(row, 'lambda', result['lambda_exact']); interval(row, 'frequency_gap', result['frequency_gap']); elements.append(row)
        for result in raw['alternatives']:
            row = dict(identity, support_factor_exact=result['support_factor_exact'], kappa_alternative_exact=result['kappa_alternative_exact'],
                       rigidity_ratio_exact=result['rigidity_ratio_exact'], physical_root_stiffness_ratio_exact=result['physical_root_stiffness_ratio_exact'],
                       static_compliance_ratio_exact=result['static_compliance_ratio_exact'], correlated_definitions=True)
            for label in ('beta_alternative', 'mu_alternative', 'frequency_squared_ratio', 'characteristic_residual'):
                interval(row, label, result[label])
            for item in result['isotropic_diagnostics']:
                row['nu_'+item['source_nu_exact']+'_alternative_exact'] = item['alternative_nu_exact']
                row['nu_'+item['source_nu_exact']+'_domain_status'] = item['status']
            alternatives.append(row)
    for mu in common.load(STAGE/'inputs.json')['root_inertia_ratios_exact']:
        selected = [r for r in study['rows'] if r['mu_exact'] == mu]; inverses = Counter(r['massless_pair_inverse']['status'] for r in selected)
        freq = [r['frequency_over_massless_same_support'] for r in selected]
        admitted = [r['massless_pair_inverse']['inferred_G_over_true'] for r in selected if r['massless_pair_inverse']['status'] == 'ADMITTED']
        bounds = [str(min(Q(v[0]) for v in freq)), str(max(Q(v[1]) for v in freq))]
        shown = outward(bounds)
        gbounds = [str(min(Q(v[0]) for v in admitted)), str(max(Q(v[1]) for v in admitted))] if admitted else None
        gshown = outward(gbounds) if gbounds else ['', '']
        summary.append({'mu_exact': mu, 'cases': len(selected), 'massless_pair_admitted': inverses['ADMITTED'],
                        'massless_pair_incompatible': inverses['INCOMPATIBLE'], 'massless_pair_unresolved': inverses['UNRESOLVED'],
                        'first_frequency_ratio_min_outward': shown[0], 'first_frequency_ratio_max_outward': shown[1],
                        'admitted_G_ratio_min_outward': gshown[0], 'admitted_G_ratio_max_outward': gshown[1]})
    tables = {'root-inertia-cases.csv': cases, 'root-inertia-modes.csv': modes, 'root-inertia-FE.csv': elements,
              'root-inertia-alternatives.csv': alternatives, 'root-inertia-summary.csv': summary}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    example = next(r for r in study['rows'] if r['kappa_exact'] == '1' and r['mu_exact'] == '1/4')
    analysis = {'version': common.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT},
                'counts': study['counts'], 'independent_counts': audit['counts'], 'display': summary,
                'all_alternative_nu_diagnostics': dict(Counter(v['status'] for r in study['rows'] for a in r['alternatives'] for v in a['isotropic_diagnostics'])),
                'higher_modes_below_massless_n_pi': sum(Q(m['beta_exact'][1]) < Q('3.141592653589793238462643383279')*m['mode_index'] for r in study['rows'] for m in r['modes'] if m['mode_index']),
                'example_selected_after_capture': {'kappa_exact': '1', 'mu_exact': '1/4', 'first_beta_outward': outward(example['modes'][0]['beta_exact']),
                     'frequency_ratio_outward': outward(example['frequency_over_massless_same_support']),
                     'massless_inverse_status': example['massless_pair_inverse']['status'],
                     'massless_G_ratio_outward': outward(example['massless_pair_inverse']['inferred_G_over_true']) if example['massless_pair_inverse']['inferred_G_over_true'] else None,
                     'alternative': example['alternatives'][0]},
                'CSV': {name: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[name])} for name, raw in payloads.items()},
                'new_measurements': 0, 'readouts_are_model_generated': True, 'physical_validation': False,
                'global_parameter_uniqueness_claimed': False, 'alternative_enclosures_are_correlated_definitions': True,
                'rotor_qualification': False, 'operating_authority': 'none'}
    return analysis, tables, payloads


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    analysis, tables, payloads = analyze(); payloads['root-inertia-analysis.json'] = common.encoded(analysis)
    for name, raw in payloads.items():
        assert len(raw) <= 4194304
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'table_rows': sum(map(len, tables.values())), 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows), 'summary': analysis['display']})


if __name__ == '__main__':
    main()
