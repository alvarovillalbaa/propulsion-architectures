"""Postcapture bound-recipe audit,independent of the shared driver formula."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
import analyze_load_harmonic as presentation
record, OWNER, STAGE, OUT = presentation.record, presentation.OWNER, presentation.STAGE, presentation.OUT
FREEZE, STUDY, AUDIT = presentation.FREEZE, presentation.STUDY, presentation.AUDIT


def root(x):
    """Independent integer Newton iteration with final rational inequalities."""
    x = F(x)
    assert x >= 0
    scaled = x.numerator << 128
    n = scaled // x.denominator
    if n == 0:
        floor = 0
    else:
        floor = 1 << ((n.bit_length() + 1) // 2)
        while True:
            next_value = (floor + n // floor) // 2
            if next_value >= floor:
                break
            floor = next_value
    assert floor * floor * x.denominator <= scaled < (floor + 1) ** 2 * x.denominator
    ceil = floor if floor * floor * x.denominator == scaled else floor + 1
    return F(floor, 2**64), F(ceil, 2**64)


def relative(row):
    if F(row['forcing_squared_s_minus2']) == 0:
        return F(0), F(0)
    lower = F(row['continuum_first_mode_lower_s_minus2'])
    nu2 = F(row['forcing_squared_s_minus2'])
    gap = lower - nu2
    assert gap > 0
    # Expand R/c into R*ell/(ell-nu²);do not call the shared driver recipe.
    uncertainty = F(row['static_residual_upper_sqrtJ']) + F(row['dynamic_residual_upper_sqrtJ']) * lower / gap
    low = max(F(0), F(row['difference_norm_lower_sqrtJ']) - uncertainty) / F(row['static_norm_upper_sqrtJ'])
    high = min((F(row['difference_norm_upper_sqrtJ']) + uncertainty) / F(row['static_norm_lower_sqrtJ']), nu2 / gap)
    assert 0 <= low <= high
    return low, high


def build():
    import audit
    record.checked(FREEZE)
    r = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    parent, sources = record.parents()
    operators = {o['operator_id']: o for o in parent['operators']}
    cards = {c['card']['card_id']: c['card'] for c in parent['cards']}
    patterns = {s['case']: s for s in sources['sources']}
    forms, states, rows = {}, {}, []
    for trial in r['trials']:
        q = r['queries'][trial['query_id']]
        view = r['views'][q['view']]
        p = trial['curvature_dimension_per_cell']
        key = q['case'], p
        if key not in forms:
            mesh = record.mesh(cards[view['card_id']], patterns[q['case']]['aerodynamic'])
            forms[key] = mesh, audit.forms(mesh, p)
        mesh, form = forms[key]
        op = operators[q['operator_id']]
        omega2 = F(op['Omega_squared_s_minus2'])
        low = F(op['continuum_squared_frequency_interval_s_minus2'][0])
        nu2 = F(q['forcing_squared_s_minus2'])
        skey = q['view'], p
        if skey not in states:
            states[skey] = audit.state(mesh, form, omega2, F(0))
        st = states[skey]
        dy = st if nu2 == 0 else audit.state(mesh, form, omega2, nu2)
        assert record.digest(dy['x']) == trial['dynamic_state']['coefficients_sha256']
        assert record.digest([dy['norm2'], dy['residual2']]) == trial['dynamic_state']['energy_and_residual_sha256']
        delta = [dy['x'][i] - st['x'][i] for i in range(len(st['x']))]
        dsq = sum(delta[i] * st['A'][i][j] * delta[j] for i in range(len(delta)) for j in range(len(delta)))
        dl, du = root(dsq)
        sl = root(st['norm2'])[0]
        su = root(st['norm2'] + st['residual2'])[1]
        row = {'trial_id': trial['trial_id'], 'query_id': trial['query_id'], 'forcing_squared_s_minus2': str(nu2),
            'continuum_first_mode_lower_s_minus2': str(low), 'static_norm_lower_sqrtJ': str(sl), 'static_norm_upper_sqrtJ': str(su),
            'static_residual_upper_sqrtJ': str(root(st['residual2'])[1]), 'dynamic_residual_upper_sqrtJ': str(root(dy['residual2'])[1]),
            'difference_norm_lower_sqrtJ': str(dl), 'difference_norm_upper_sqrtJ': str(du),
            'exact_difference_energy_sha256': record.digest([dsq])}
        assert record.pack(relative(row)) == trial['relative_error_interval']
        rows.append(row)
    assert len(rows) == 294
    return {'status': 'PASS', 'version': 'ae03/load-harmonic-bound-recipe-audit/1.0.0',
        'checker_sha256': record.sha(Path(__file__)), 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'postcapture_verification': True, 'primary_model_study_or_shared_relative_bound_function_called': False,
        'independent_quadrature_kernel_reused': True, 'independent_integer_Newton_roots': True,
        'paired_trial_recipes_reconstructed': len(rows), 'rows': rows, 'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    obj = build()
    path = OUT / 'load-harmonic-bound-proof.json'
    if a.check:
        assert path.read_bytes() == record.encoded(obj)
    else:
        record.write(path, obj)
    print({'status': 'PASS', 'independent_bound_recipes': 294, 'sha256': record.sha(path)})
