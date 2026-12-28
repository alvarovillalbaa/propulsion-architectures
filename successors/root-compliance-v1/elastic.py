"""Directed continuum root, support bias and prospective readout algebra."""
from fractions import Fraction as F
from source import I, arithmetic as a


def logarithm(value):
    value = I(value)
    if value.lo <= 0:
        raise ValueError('positive logarithm argument required')
    return I(a.LOW.next_minus(a.LOW.ln(value.lo)), a.HIGH.next_plus(a.HIGH.ln(value.hi)))


def exponential(value):
    value = I(value)
    return I(a.LOW.next_minus(a.LOW.exp(value.lo)), a.HIGH.next_plus(a.HIGH.exp(value.hi)))


def trig(value, cosine=False):
    return a.trig_box(I(value), cosine)


def root(kappa, width=F('1e-30'), limit=128):
    kappa = F(kappa)
    if not F(1, 10) <= kappa <= 10 ** 6 or width <= 0 or type(limit) is not int or limit < 1:
        raise ValueError('registered positive finite support and root resources required')
    lo, hi = F(0), F(a.pi_bounds().lo) / 2
    def residual(z):
        return I(z) * trig(z) - kappa * trig(z, True)
    if residual(lo).hi >= 0 or residual(hi).lo <= 0:
        raise ValueError('root sign bracket not certified')
    iterations = 0
    while hi - lo > width:
        if iterations >= limit:
            raise ValueError('root refinement budget exhausted')
        mid = (lo + hi) / 2; value = residual(mid)
        if value.hi < 0:
            lo = mid
        elif value.lo > 0:
            hi = mid
        else:
            raise ValueError('root sign unresolved at registered precision')
        iterations += 1
    return {'kappa_exact': str(kappa), 'z_exact': [str(lo), str(hi)],
            'width_exact': str(hi - lo), 'iterations': iterations,
            'endpoint_residuals': [residual(lo).dump(), residual(hi).dump()]}


def signature(z):
    return z.square() + z * trig(z, True) / trig(z)


def quantities(record):
    z = I(*record['z_exact']); k = F(record['kappa_exact']); pi = a.pi_bounds()
    r = 2 * z / pi; r2 = r.square()
    sn, cs = trig(z), trig(z, True)
    derivative = 2 * z + cs / sn - z / sn.square()
    if derivative.lo <= 0:
        raise ValueError('prospective signature derivative not positive')
    kap_prime = sn / cs + z / cs.square()
    sig = signature(z)
    condition = sig / k * kap_prime / derivative
    shift = logarithm(r2)
    magnitude = -shift
    budgets = {str(g): 'WITHIN' if magnitude.hi <= g else 'EXCEEDS' if magnitude.lo > g else 'INDETERMINATE'
               for g in [F(0), F(1, 1000), F(1, 100)]}
    return {'frequency_ratio': r.dump(), 'apparent_G_over_true_G': r2.dump(),
            'G_required_over_parent_G': (I(1) / r2).dump(),
            'root_equivalent_log_Q_shift': shift.dump(), 'parent_log_Q_budget_status': budgets,
            'static_signature_S': sig.dump(), 'log_kappa_per_log_S_condition': condition.dump()}


def threshold(kind, tolerance):
    tolerance = F(tolerance)
    if kind not in ('frequency_relative', 'apparent_G_relative', 'log_Q_absolute') or not 0 < tolerance < 1:
        raise ValueError('registered bias kind and relative tolerance required')
    ratio = (I(1 - tolerance) if kind == 'frequency_relative' else
             I(1 - tolerance).sqrt() if kind == 'apparent_G_relative' else exponential(I(-tolerance / 2)))
    z = a.pi_bounds() * ratio / 2
    kappa = z * trig(z) / trig(z, True)
    return {'kind': kind, 'tolerance_exact': str(tolerance),
            'minimum_kappa_enclosure': kappa.dump(), 'target_z_enclosure': z.dump()}


def physical_case(card, section, reading, record=None):
    nu = F(reading['prediction']['nu']); material = card['material']; geometry = card['geometry']
    L = F(geometry['span_m']); rho = F(material['density_kg_m3'])
    ratio = F(reading['prediction']['G_over_rho_exact']); G = ratio * rho
    J = I(section['J_lower_exact'], section['J_upper_exact']); rigidity = G * J
    base = I(reading['prediction']['frequency_lower_exact'], reading['prediction']['frequency_upper_exact'])
    if record is None:
        return {'nu_exact': str(nu), 'support': 'PERFECT_CLAMP_LIMIT',
                'frequency_Hz': base.dump(), 'frequency_ratio': ['1', '1'],
                'forward_root_stiffness_Nm_per_rad': None, 'same_frequency_family_root_stiffness_Nm_per_rad': None,
                'static_tip_compliance_rad_per_Nm': (I(L) / rigidity).dump(),
                'apparent_clamped_nu': I(nu).dump(), 'nu_required_for_parent_frequency': I(nu).dump(),
                'physical_validation': False}
    q = quantities(record); k = F(record['kappa_exact']); r = I(*q['frequency_ratio']); r2 = r.square()
    apparent = (1 + nu) * (I(1) / r2) - 1
    inverse = (1 + nu) * r2 - 1
    return {'nu_exact': str(nu), 'support': 'FINITE_ROOT_SPRING', 'kappa_exact': str(k),
            'frequency_Hz': (base * r).dump(), **q,
            'forward_root_stiffness_Nm_per_rad': (k * rigidity / L).dump(),
            'same_frequency_family_root_stiffness_Nm_per_rad': (k * rigidity / L / r2).dump(),
            'static_tip_compliance_rad_per_Nm': (I(L) / rigidity * (1 + 1 / k)).dump(),
            'apparent_clamped_nu': apparent.dump(),
            'apparent_nu_outside_isotropic_domain': apparent.lo <= -1 or apparent.hi >= F(1, 2),
            'nu_required_for_parent_frequency': inverse.dump(),
            'physical_validation': False}

