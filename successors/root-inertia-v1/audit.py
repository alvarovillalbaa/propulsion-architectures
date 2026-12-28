"""Independent Decimal110spectrum and rational block-LDLFE verification."""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import time
import common


def need(value, reason):
    if not value:
        raise ValueError(reason)


def dec(value):
    value = Q(value)
    return D(value.numerator)/D(value.denominator)


def pi_value():
    def atan(inverse, count):
        x = D(1)/inverse; term = x; total = D(0)
        for n in range(count):
            total += term/(2*n+1); term *= -x*x
        return total
    return 16*atan(5, 160)-4*atan(239, 64)


def trigonometric(x, cosine=False):
    term = D(1) if cosine else x; total = term
    for n in range(1, 96):
        a, b = (2*n-1, 2*n) if cosine else (2*n, 2*n+1)
        term *= -x*x/D(a*b); total += term
    return total


def box(values, point, label):
    need(len(values) == 2, label+'bounds')
    lo, hi = map(dec, values)
    need(lo <= point <= hi, label+'Decimal110control outside enclosure')


def spectrum_root(k, mu, proposal):
    b = proposal
    for _ in range(16):
        sn, cs = trigonometric(b), trigonometric(b, True)
        tan = sn/cs
        change = (b*tan+mu*b*b-k)/(tan+b/(cs*cs)+2*mu*b)
        b -= change
        if abs(change) < D('1e-95'):
            return b
    raise ValueError('Decimal110root budget')


def inverse_root(S, proposal):
    b = proposal
    for _ in range(16):
        sn, cs = trigonometric(b), trigonometric(b, True)
        change = (b*b+b*cs/sn-S)/(2*b+cs/sn-b/(sn*sn))
        b -= change
        if abs(change) < D('1e-90'):
            return b
    raise ValueError('Decimal110inverse budget')


def ldl_count(kappa, mu, n, value):
    # Independently assemble element energy/mass contributions.
    diagonal_K = [Q(0)]*(n+1); diagonal_M = [Q(0)]*(n+1); off_K = [Q(0)]*n; off_M = [Q(0)]*n
    for i in range(n):
        diagonal_K[i] += n; diagonal_K[i+1] += n; off_K[i] -= n
        diagonal_M[i] += Q(2, 6*n); diagonal_M[i+1] += Q(2, 6*n); off_M[i] += Q(1, 6*n)
    diagonal_K[0] += kappa; diagonal_M[0] += mu
    diagonal = [k-value*m for k, m in zip(diagonal_K, diagonal_M)]
    off = [k-value*m for k, m in zip(off_K, off_M)]
    negatives = 0; i = 0
    while i <= n:
        pivot = diagonal[i]
        if pivot:
            negatives += pivot < 0
            if i < n:
                diagonal[i+1] -= off[i]*off[i]/pivot
            i += 1
        elif i == n:
            i += 1  # exact zero eigenvalue is not counted as negative
        else:
            need(off[i] != 0, 'nonzero off diagonal for exact2x2pivot')
            # det([[0,b],[b,c]])=-b²:one negative;inverse lower-right entry0.
            negatives += 1; i += 2
    return negatives


def verify(report, protocol, inputs, freeze, study_sha):
    began = time.monotonic()
    fixed = {'version': common.VERSION, 'status': 'PASS', 'freeze_sha256': freeze,
             'source_binding_sha256': common.sha(common.HERE/'source-binding.json'), 'errors': [], 'new_measurements': 0,
             'new_untouched_holdout': False, 'material_parameters_identified': False, 'physical_validation': False,
             'rotor_qualification': False, 'operating_authority': 'none', 'readouts_are_model_generated': True, 'source_outcomes_changed': False}
    need(set(report) == set(fixed)|{'rows', 'statics', 'counts'}, 'report fields')
    for key, value in fixed.items():
        need(type(report[key]) is type(value) and report[key] == value, 'report metadata:'+key)
    expected = [(k, mu) for k in inputs['support_ratios_exact'] for mu in inputs['root_inertia_ratios_exact']]
    need(len(report['rows']) == len(expected) == protocol['forward_cases'], 'all forward cases retained')
    parent = common.load(common.OWNER/'successors/root-compliance-v1/results/study.json')
    parent_roots = {r['kappa_exact']: r for r in parent['roots']}
    counts = {'continuum_modes': 0, 'FE_eigenvalue_brackets': 0, 'exact_FE_inertia_counts': 0,
              'finest_FE_gates': 0, 'ambiguity_witnesses': 0, 'isotropic_nu_diagnostics': 0,
              'exact_static_controls': 0, 'parent_massless_parities': 0, 'modal_mass_controls': 0}
    statuses = Counter(); base = {}
    with localcontext() as ctx:
        ctx.prec = 110; pi = pi_value()
        for row, (ks, ms) in zip(report['rows'], expected, strict=True):
            k, mu = dec(ks), dec(ms)
            need(set(row) == {'kappa_exact', 'mu_exact', 'status', 'modes', 'FE', 'static_shape_exact',
                             'frequency_over_massless_same_support', 'massless_pair_inverse', 'alternatives'}, 'case fields')
            need(row['kappa_exact'] == ks and row['mu_exact'] == ms and row['status'] == 'PASS', 'case identity/status')
            need(Q(row['static_shape_exact']) == 1+1/Q(ks), 'static shape independent of root inertia')
            need(len(row['modes']) == protocol['modes_per_case'], 'all modes retained')
            points = []
            for index, mode in enumerate(row['modes']):
                need(set(mode) == {'mode_index', 'beta_exact', 'endpoint_residuals', 'rod_modal_mass_shape',
                                  'root_modal_mass_fraction', 'frequency_over_perfect_clamp_same_mode', 'apparent_clamped_G_over_true'}, 'mode fields')
                lo, hi = map(dec, mode['beta_exact']); need(mode['mode_index'] == index and 0 < hi-lo <= dec(protocol['continuum_root_width_exact']), 'mode bracket width/index')
                branch_lo = D(0) if index == 0 else (D(index)-D('.5'))*pi
                branch_hi = (D(index)+D('.5'))*pi
                need(branch_lo < lo < hi < branch_hi, 'correct full pole-to-pole branch')
                for b, enclosure, sign in zip((lo, hi), mode['endpoint_residuals'], (-1, 1), strict=True):
                    residual = (-1)**index*(b*trigonometric(b)+(mu*b*b-k)*trigonometric(b, True))
                    box(enclosure, residual, 'endpoint residual ')
                    need(dec(enclosure[1]) < 0 if sign < 0 else dec(enclosure[0]) > 0, 'signed continuum bracket')
                b = spectrum_root(k, mu, (lo+hi)/2); need(lo < b < hi, 'independent continuum root')
                points.append(b); rod = D('.5')+trigonometric(2*b)/(4*b); hub = mu*trigonometric(b, True)**2
                box(mode['rod_modal_mass_shape'], rod, 'rod modal mass ')
                box(mode['root_modal_mass_fraction'], hub/(rod+hub), 'root modal fraction ')
                ratio = b/((D(index)+D('.5'))*pi)
                box(mode['frequency_over_perfect_clamp_same_mode'], ratio, 'clamped mode ratio ')
                box(mode['apparent_clamped_G_over_true'], ratio*ratio, 'clamped material ratio ')
                counts['continuum_modes'] += 1; counts['modal_mass_controls'] += 1
            if mu == 0:
                base[ks] = points[0]; old = parent_roots[ks]
                need(dec(old['z_exact'][0]) < points[0] < dec(old['z_exact'][1]), 'old massless first-root parity')
                counts['parent_massless_parities'] += 1
            box(row['frequency_over_massless_same_support'], D(1) if mu == 0 else points[0]/base[ks], 'same-support frequency ')
            need(len(row['FE']) == len(points)*len(protocol['finite_element_meshes']), 'all FE solves retained')
            for mode_index in range(3):
                previous = None
                for j, n in enumerate(protocol['finite_element_meshes']):
                    result = row['FE'][mode_index*len(protocol['finite_element_meshes'])+j]
                    need(set(result) == {'elements', 'mode_index', 'lambda_exact', 'exact_inertia_counts', 'frequency_gap'}, 'FE fields')
                    need(result['elements'] == n and result['mode_index'] == mode_index, 'FE identity')
                    lq, hq = map(Q, result['lambda_exact']); need(0 < hq-lq == 2*Q(protocol['FE_eigenvalue_radius_exact']) and lq > 0, 'FE fixed-radius bracket')
                    inertia = [ldl_count(Q(ks), Q(ms), n, v) for v in (lq, hq)]
                    need(inertia == result['exact_inertia_counts'] == [mode_index, mode_index+1], 'independent block-LDLmode counts')
                    bl, bh = map(dec, row['modes'][mode_index]['beta_exact'])
                    gap_lo, gap_hi = dec(lq).sqrt()/bh-1, dec(hq).sqrt()/bl-1
                    need(dec(result['frequency_gap'][0]) <= gap_lo <= gap_hi <= dec(result['frequency_gap'][1]), 'FE frequency gap endpoints')
                    need(dec(hq) >= bl*bl and (previous is None or dec(lq) <= previous), 'nested/continuum consistency')
                    previous = dec(hq)
                    if j == len(protocol['finite_element_meshes'])-1:
                        need(dec(result['frequency_gap'][1]) <= dec(protocol['FE_finest_frequency_relative_gap_max_exact']), 'finest FE gate')
                        counts['finest_FE_gates'] += 1
                    counts['FE_eigenvalue_brackets'] += 1; counts['exact_FE_inertia_counts'] += 2
            pair = row['massless_pair_inverse']; S = points[0]**2*(1+1/k)
            box(pair['signature'], S, 'static-frequency signature ')
            if S < 1 or S > pi*pi/4:
                need(pair['status'] == 'INCOMPATIBLE' and pair['massless_beta_exact'] is None and pair['inferred_G_over_true'] is None, 'massless pair refusal')
            else:
                need(pair['status'] == 'ADMITTED', 'massless pair admission')
                il, ih = map(dec, pair['massless_beta_exact']); ib = inverse_root(S, (il+ih)/2)
                need(0 < il < ib < ih < pi/2, 'massless inverse root enclosure')
                box(pair['inferred_G_over_true'], points[0]**2/(ib*ib), 'counterfactual inferred G ')
            statuses[pair['status']] += 1
            need(len(row['alternatives']) == len(inputs['alternative_support_factors_exact']), 'all ambiguity witnesses retained')
            for alt, alpha_s in zip(row['alternatives'], inputs['alternative_support_factors_exact'], strict=True):
                alpha, kq = Q(alpha_s), Q(ks); ka = alpha*kq; ratio_q = (1+1/ka)/(1+1/kq); ratio = dec(ratio_q)
                need(alt['support_factor_exact'] == alpha_s and Q(alt['kappa_alternative_exact']) == ka and Q(alt['rigidity_ratio_exact']) == ratio_q < 1, 'alternative support/rigidity definitions')
                need(Q(alt['physical_root_stiffness_ratio_exact']) == alpha*ratio_q > 1, 'distinct physical spring')
                ba = points[0]/ratio.sqrt(); ma = (dec(ka)-ba*trigonometric(ba)/trigonometric(ba, True))/(ba*ba)
                need(ma > 0 and 0 < ba < pi/2 and alt['coefficient_enclosures_are_correlated_definitions'], 'positive first-mode correlated alternative')
                box(alt['beta_alternative'], ba, 'alternative beta '); box(alt['mu_alternative'], ma, 'alternative inertia ')
                need(dec(alt['mu_alternative'][0]) > 0 and dec(alt['beta_alternative'][1]) < pi/2, 'full alternative enclosure admission')
                need(dec(alt['characteristic_residual'][0]) <= 0 <= dec(alt['characteristic_residual'][1]), 'alternative characteristic identity')
                box(alt['frequency_squared_ratio'], D(1), 'equal frequency ')
                need(Q(alt['static_compliance_ratio_exact']) == (1+1/ka)/(ratio_q*(1+1/kq)) == 1, 'exact equal compliance')
                need(len(alt['isotropic_diagnostics']) == len(inputs['poisson_diagnostics_exact']), 'all nu diagnostics')
                for item, nu_s in zip(alt['isotropic_diagnostics'], inputs['poisson_diagnostics_exact'], strict=True):
                    nu = (1+Q(nu_s))/ratio_q-1
                    need(item == {'source_nu_exact': nu_s, 'alternative_nu_exact': str(nu), 'status': 'IN_DOMAIN' if -1 < nu < Q(1, 2) else 'OUTSIDE_ISOTROPIC_DOMAIN'}, 'fixed-E isotropic diagnostic')
                    counts['isotropic_nu_diagnostics'] += 1
                counts['ambiguity_witnesses'] += 1
            need(time.monotonic()-began <= protocol['phase_wall_seconds'], '300s independent cap')
        need(len(report['statics']) == len(inputs['support_ratios_exact']), 'all static controls')
        for item, ks in zip(report['statics'], inputs['support_ratios_exact'], strict=True):
            need(item == {'kappa_exact': ks, 'tip_compliance_exact': str(1+1/Q(ks))}, 'exact series static control')
            counts['exact_static_controls'] += 1
    need(report['counts'] == {'forward_cases': len(expected), 'continuum_modes': counts['continuum_modes'], 'FE_modes': counts['FE_eigenvalue_brackets'],
          'ambiguity_witnesses': counts['ambiguity_witnesses'], 'massless_inverse_statuses': dict(statuses)}, 'summary counts')
    return {'version': common.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'study_sha256': study_sha, 'counts': counts,
            'massless_inverse_statuses': dict(statuses), 'primary_spectrum_or_FE_modules_imported': False,
            'shared_written_equations_branch_and_witness_proof': True, 'formal_proof_assistant': False,
            'physical_validation': False, 'material_parameters_identified': False, 'rotor_qualification': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True); parser.add_argument('--audit-sha256')
    args = parser.parse_args(); protocol = common.checked(args.freeze_sha256); path = common.HERE/'results/audit.json'; source = common.HERE/'results/study.json'
    need(common.sha(source) == args.study_sha256, 'external study binding'); need(args.mode != 'capture' or not path.exists(), 'preserve first audit')
    if args.mode == 'replay':
        need(common.sha(path) == args.audit_sha256, 'external audit binding')
    result = verify(common.load(source), protocol, common.load(common.HERE/'inputs.json'), args.freeze_sha256, args.study_sha256)
    if args.mode == 'capture':
        common.write(path, result)
    else:
        need(common.encoded(result) == path.read_bytes(), 'exact audit replay mismatch')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': common.sha(path)})


if __name__ == '__main__':
    main()
