"""Read-only source joins; no physical parameter or eigenvalue fit."""
from fractions import Fraction as Q
import record


def inputs(p):
    k, b = record.parents()
    old = record.load(record.OWNER/'successors/kelvin-bending-v1/protocol.json')
    if p['mass_cards'] != old['mass_cards'] or p['material_cards'] != old['material_cards']:
        raise ValueError('unchanged old parameter rectangles')
    operators = []
    for op, kop in zip(b['operators'], k['operators'], strict=True):
        if any(op[n] != kop[n] for n in ['operator_id', 'rpm', 'card_id', 'Omega_squared_s_minus2']):
            raise ValueError('operator source join')
        zero = next(o for o in b['operators'] if o['card_id'] == op['card_id'] and o['rpm'] == 0)
        L = Q(op['continuum_squared_frequency_interval_s_minus2'][0])
        L0 = Q(zero['continuum_squared_frequency_interval_s_minus2'][0])
        z = Q(op['Omega_squared_s_minus2'])*Q(kop['centrifugal_trace_s2'])
        eta = Q(kop['relative_centrifugal_form_upper'])
        if eta != z/(1+z) or not 0 < L0 <= L:
            raise ValueError('source coercivity constants')
        operators.append({'operator_id': op['operator_id'], 'card_id': op['card_id'], 'rpm': op['rpm'],
            'L_s_minus2': L, 'L0_s_minus2': L0, 'relative_centrifugal_form_upper': eta,
            'source_spectrum_sha256': record.digest(op), 'source_material_operator_sha256': record.digest(kop)})
    return k, b, operators
