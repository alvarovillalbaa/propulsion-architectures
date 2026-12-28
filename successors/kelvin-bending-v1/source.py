"""Pinned continuum geometry/spectrum and the complete old mass-damping cohort."""
from fractions import Fraction as Q
import record

PINS = {
    'modal-damping-v1': {
        'freeze.json': 'a982870015b06ed7500794448b4e389713fdc41819a7c33d32f53772e20fe137',
        'protocol.json': 'e56f64931df86e089dcc47d2839d4f8529f1bad924aae81513df5ab760cfcd09',
        'results/study.json': '532fd21fc3c187adcd4549a094c909d067fd59495520892ead128417b78540e5',
        'results/audit.json': 'd63ef76d6397d454164efc667a146e097f99fe9a9a4003c0fbc5cb989f6d8a4d'},
    'bending-dynamics-v1': {
        'freeze.json': 'c4a38b0332b72183fda7373af45795c20bb4cac55e1ac50aa8ed1fb47832cb63',
        'protocol.json': '61f0cc0b0c85b5056838f3fd931c5fe344d3c312296c59fb5bd4afd654f24dc1',
        'results/study.json': '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
        'results/audit.json': 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca'}}


def accepted():
    reports = {}
    for stage, pins in PINS.items():
        base = record.OWNER/'successors'/stage
        for n, v in pins.items():
            if len(v) != 64 or record.sha(base/n) != v:
                raise ValueError('parent identity:'+stage+'/'+n)
        r, a = [record.load(base/n) for n in ['results/study.json', 'results/audit.json']]
        summary = a['counts'] if stage == 'modal-damping-v1' else a['summary']
        if r['status'] != a['status'] or r['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or summary != r['counts']:
            raise ValueError('accepted parent audit:'+stage)
        reports[stage] = r
    mass, spectrum = [reports[n] for n in PINS]
    if len(mass['rows']) != 624 or len(mass['decisions']) != 1872 or len(spectrum['operators']) != 17 or len(spectrum['views']) != 26:
        raise ValueError('complete inherited cohort')
    for rid, row in enumerate(mass['rows']):
        op = spectrum['operators'][row['operator_id']]
        if row['row_id'] != rid or op['rpm'] != row['rpm'] or op['continuum_squared_frequency_interval_s_minus2'] != row['continuum_squared_frequency_interval_s_minus2']:
            raise ValueError('operator/row join')
    return mass, spectrum


def sections(card):
    parts = [{k: Q(s[k]) for k in ['a', 'b', 'B', 'mu']} for s in card['sections']]
    end = Q(0)
    for s in parts:
        if s['a'] != end or not s['b'] > s['a'] or min(s['B'], s['mu']) <= 0:
            raise ValueError('positive contiguous beam sections')
        end = s['b']
    if not parts or Q(card['root_radius_m']) < 0:
        raise ValueError('beam domain')
    return parts
