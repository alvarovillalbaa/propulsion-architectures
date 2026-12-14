"""Root modes,modal mass and correlated equal-readout constructions."""
from fractions import Fraction as Q
from numeric import I, PI, trig, signature_inverse


def quantities(record, mu):
    beta = I(*record['beta_exact']); index = record['mode_index']
    sn, cs = trig(2*beta), trig(beta, True)
    rod_mass = I(Q(1, 2))+sn/(4*beta)
    root_mass = mu*cs.square()
    if rod_mass.lo <= 0 or (rod_mass+root_mass).lo <= 0:
        raise ValueError('positive generalized modal mass')
    ratio = beta/((Q(index)+Q(1, 2))*PI)
    return {'rod_modal_mass_shape': rod_mass.dump(), 'root_modal_mass_fraction': (root_mass/(rod_mass+root_mass)).dump(),
            'frequency_over_perfect_clamp_same_mode': ratio.dump(), 'apparent_clamped_G_over_true': ratio.square().dump()}


def inverse_pair(beta, kappa, protocol):
    b = I(beta); S = b.square()*(1+1/kappa)
    if S.hi < 1 or S.lo > (PI.square()/4).hi:
        return {'status': 'INCOMPATIBLE', 'signature': S.dump(), 'massless_beta_exact': None, 'inferred_G_over_true': None}
    if S.lo <= 1 or S.hi >= (PI.square()/4).lo:
        return {'status': 'UNRESOLVED', 'signature': S.dump(), 'massless_beta_exact': None, 'inferred_G_over_true': None}
    lo = signature_inverse(Q(S.lo), protocol)[0]; hi = signature_inverse(Q(S.hi), protocol)[1]
    return {'status': 'ADMITTED', 'signature': S.dump(), 'massless_beta_exact': [str(lo), str(hi)],
            'inferred_G_over_true': (b.square()/I(lo, hi).square()).dump()}


def alternative(beta, kappa, alpha, inputs):
    other_kappa = alpha*kappa
    ratio = (1+1/other_kappa)/(1+1/kappa)
    b = I(beta)/I(ratio).sqrt()
    mu = (I(other_kappa)-b*trig(b)/trig(b, True))/b.square()
    if alpha <= 1 or ratio >= 1 or mu.lo <= 0 or b.lo <= 0 or b.hi >= Q(PI.lo)/2:
        raise ValueError('positive alternative root-inertia/first-branch construction')
    residual = b*trig(b)+(mu*b.square()-other_kappa)*trig(b, True)
    frequency = ratio*b.square()/I(beta).square()
    if not (residual.lo <= 0 <= residual.hi and frequency.lo <= 1 <= frequency.hi):
        raise ValueError('equal-readout defining identities')
    diagnostics = []
    for nu in map(Q, inputs['poisson_diagnostics_exact']):
        value = (1+nu)/ratio-1
        diagnostics.append({'source_nu_exact': str(nu), 'alternative_nu_exact': str(value),
                            'status': 'IN_DOMAIN' if -1 < value < Q(1, 2) else 'OUTSIDE_ISOTROPIC_DOMAIN'})
    return {'support_factor_exact': str(alpha), 'kappa_alternative_exact': str(other_kappa),
            'rigidity_ratio_exact': str(ratio), 'physical_root_stiffness_ratio_exact': str(alpha*ratio),
            'beta_alternative': b.dump(), 'mu_alternative': mu.dump(), 'characteristic_residual': residual.dump(),
            'frequency_squared_ratio': frequency.dump(), 'static_compliance_ratio_exact': str((1+1/other_kappa)/(ratio*(1+1/kappa))),
            'isotropic_diagnostics': diagnostics, 'coefficient_enclosures_are_correlated_definitions': True}
