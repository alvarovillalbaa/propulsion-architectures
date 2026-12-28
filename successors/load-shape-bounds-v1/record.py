"""Strict local records; exact decimal reinterpretation of frozen authored cases."""
import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/load-shape-bounds/1.0.0'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def unique(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_float=str,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def exclusive(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(obj))


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze differs')
    freeze = load(HERE/'freeze.json')
    if freeze['version'] != VERSION:
        raise ValueError('version differs')
    for name, digest in freeze['files_sha256'].items():
        p = Path(name)
        if p.is_absolute() or '..' in p.parts or (HERE/p).is_symlink() or sha(HERE/p) != digest:
            raise ValueError('frozen stage changed:' + name)
    binding = load(HERE/'source-binding.json')
    for name, digest in binding['owner_files'].items():
        if sha(OWNER/name) != digest:
            raise ValueError('earlier source changed:' + name)
    return load(HERE/'protocol.json')


def source_cases(protocol):
    parent = load(OWNER/'successors/spanwise-blade-v1/results/diagnostic.json')
    if [r['case'] for r in parent['rows']] != protocol['cases'] or parent['attempted_cases'] != 8:
        raise ValueError('whole source case closure differs')
    rows = []
    for row in parent['rows']:
        inp, out = row['input'], row['result']
        origin = Q(inp['segments'][0]['r_inner_m'])
        materials = {m['material_id']: m for m in out['materials']}
        sections, aerodynamic, body = [], [], []
        for s in inp['segments']:
            a, b = Q(s['r_inner_m'])-origin, Q(s['r_outer_m'])-origin
            c, h = Q(s['chord_m']), Q(s['thickness_m'])
            mat = materials[s['material_id']]
            EI = Q(mat['youngs_modulus_Pa'])*c*h**3/12
            qb = Q(mat['density_kg_m3'])*c*h*Q(inp['equivalent_transverse_acceleration_m_s2'])
            sections.append({'a': a, 'b': b, 'EI': EI})
            aerodynamic.append({'a': a, 'b': b, 'q0': Q(s['aerodynamic_load_inner_N_m']), 'q1': Q(s['aerodynamic_load_outer_N_m'])})
            body.append({'a': a, 'b': b, 'q0': qb, 'q1': qb})
        rows.append({'case': row['case'], 'sections': sections, 'aerodynamic': aerodynamic, 'body': body,
            'inherited_domain_status': out['status'], 'inherited_tip_deflection_m': Q(out['interfaces'][-1]['deflection_m'])})
    return rows
