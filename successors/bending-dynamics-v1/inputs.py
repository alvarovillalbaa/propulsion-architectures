"""Source conversion only; no numerical dynamic kernel."""
from fractions import Fraction as F
import hashlib
import record


def sources():
    parent = record.parents()
    old = parent['load-shape-bounds-v1']['sources']
    spin = parent['spin-load-order-v1']['prestress_hypotheses']
    if len(old) != len(spin) or len(old) != 8:
        raise ValueError('complete source cohort differs')
    cards, roles, seen = [], [], {}
    for source, stress in zip(old, spin, strict=True):
        if source['case'] != stress['case']:
            raise ValueError('source role order differs')
        cells = [{'a': c['a_m'], 'b': c['b_m'], 'B': c['EI_N_m2'], 'mu': c['mass_per_length_kg_m']} for c in stress['cells']]
        for a, b in zip(cells, source['sections'], strict=True):
            if (a['a'], a['b'], a['B']) != (b['a'], b['b'], b['EI']):
                raise ValueError('mass/stiffness geometry link differs')
        card = {'root_radius_m': stress['root_radius_m'], 'sections': cells, 'evidence': 'INHERITED_AUTHORED_CARD'}
        identity = hashlib.sha256(record.encoded(card)).hexdigest()
        if identity not in seen:
            seen[identity] = 'card:' + str(len(cards))
            cards.append({'card_id': seen[identity], **card})
        roles.append({'case': source['case'], 'card_id': seen[identity], 'inherited_domain_status': source['inherited_domain_status'], 'rpm_values': [0, 1500, 3000]})
    if len(cards) != 5:
        raise ValueError('five inherited operator cards required')
    table = record.load(record.HERE / 'source-table.json')
    inch = F(127, 5000)
    foot = 12 * inch
    lbf = F('0.45359237') * F('9.80665')
    slug = lbf / foot
    length = F(table['length_in']) * inch
    rigidity = F(table['E_psi']) * lbf / inch ** 2 * F(table['I_in4']) * inch ** 4
    mass = F(table['mass_slug_per_in']) * slug / inch
    cards.append({'card_id': 'NASA:printed-zero-offset', 'root_radius_m': '0',
        'sections': [{'a': '0', 'b': str(length), 'B': str(rigidity), 'mu': str(mass)}],
        'evidence': 'PUBLISHED_NUMERICAL_BENCHMARK_CONDITIONAL_ZERO_OFFSET'})
    roles.append({'case': 'NASA:Table4', 'card_id': cards[-1]['card_id'], 'inherited_domain_status': 'NUMERICAL_BENCHMARK_NOT_PHYSICAL_VALIDATION', 'rpm_values': [0, 1000]})
    return cards, roles
