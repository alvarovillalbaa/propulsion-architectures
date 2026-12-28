"""Accepted continuum spectral intervals, complete views and old decisions."""
from fractions import Fraction as Q
import record

PARENT = record.OWNER/'successors/bending-dynamics-v1'
PINS = {'freeze.json': 'c4a38b0332b72183fda7373af45795c20bb4cac55e1ac50aa8ed1fb47832cb63',
    'protocol.json': '61f0cc0b0c85b5056838f3fd931c5fe344d3c312296c59fb5bd4afd654f24dc1',
    'results/study.json': '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
    'results/audit.json': 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca'}


def accepted():
    for name, digest in PINS.items():
        if record.sha(PARENT/name) != digest:
            raise ValueError('parent spectral identity:'+name)
    result, audit = [record.load(PARENT/n) for n in ['results/study.json', 'results/audit.json']]
    if result['status'] != audit['status'] or result['status'] != 'PASS' or audit['study_sha256'] != PINS['results/study.json'] or audit['summary'] != result['counts']:
        raise ValueError('parent audit binding')
    return result


def queries():
    report = accepted()
    p = record.load(PARENT/'protocol.json')
    result = []
    for view in report['views']:
        operator = report['operators'][view['operator_id']]
        if operator['operator_id'] != view['operator_id'] or operator['rpm'] != view['rpm']:
            raise ValueError('source operator/view identity')
        for order in p['forcing_orders']:
            old = [r for r in report['decisions'] if (r['case'], r['rpm'], r['operator_id'], r['forcing_order']) ==
                   (view['case'], view['rpm'], view['operator_id'], order)]
            if [r['budget'] for r in old] != p['relative_energy_error_budgets']:
                raise ValueError('complete old budget roles')
            if len({r['forcing_squared_s_minus2'] for r in old}) != 1 or len({str(r['error_norm_interval']) for r in old}) != 1:
                raise ValueError('common old query data')
            result.append({'query_id': len(result), 'case': view['case'], 'rpm': view['rpm'], 'operator_id': view['operator_id'],
                'inherited_domain_status': view['inherited_domain_status'], 'forcing_order': order,
                'forcing_squared_s_minus2': old[0]['forcing_squared_s_minus2'],
                'continuum_squared_frequency_interval_s_minus2': operator['continuum_squared_frequency_interval_s_minus2'],
                'parent_decisions': old, 'parent_query_sha256': record.digest(old)})
    if len(result) != 156 or len(report['views']) != 26 or len(report['operators']) != 17:
        raise ValueError('complete source cohort')
    return result
