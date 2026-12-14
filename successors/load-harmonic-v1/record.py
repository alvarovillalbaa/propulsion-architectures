"""Immutable input cards,strict records and exact binary rational digests."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/load-harmonic/1.0.0'
PINS = {'bending-dynamics-v1/results/study.json': '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
        'bending-dynamics-v1/results/audit.json': 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca',
        'load-shape-bounds-v1/results/study.json': '5b0a3c861d3594f9874c04ed3e13ece27a0be2bbd108a54f2b0ddb797ea1ff87'}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (list, tuple)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def load(p):
    def unique(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result
    return json.loads(Path(p).read_bytes(), object_pairs_hook=unique, parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def write(p, x):
    raw = encoded(x)
    if len(raw) > 4194304:
        raise ValueError('4MiB record cap')
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(raw)


def digest(values):
    """Length-prefixed signed integers avoid decimal string-size guards."""
    h = hashlib.sha256(b'ae03-rational-vector/1\0')
    count = 0
    for value in values:
        value = F(value)
        for n in [value.numerator, value.denominator]:
            raw = abs(n).to_bytes(max(1, (abs(n).bit_length() + 7) // 8), 'big')
            h.update(bytes([int(n < 0)]))
            h.update(len(raw).to_bytes(8, 'big'))
            h.update(raw)
        count += 1
    h.update(count.to_bytes(8, 'big'))
    return h.hexdigest()


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze')
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, h in mapping.items():
            p = base / name
            if Path(name).is_absolute() or '..' in Path(name).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != h:
                raise ValueError('bound source/path:' + name)
    return load(HERE / 'protocol.json')


def parents():
    out = {}
    for name, h in PINS.items():
        p = OWNER / 'successors' / name
        if sha(p) != h:
            raise ValueError('parent identity:' + name)
        out[name] = load(p)
    dyn = out['bending-dynamics-v1/results/study.json']
    audit = out['bending-dynamics-v1/results/audit.json']
    assert dyn['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == PINS['bending-dynamics-v1/results/study.json']
    return dyn, out['load-shape-bounds-v1/results/study.json']


def mesh(card, load):
    sections = [{k: F(v) for k, v in c.items()} for c in card['sections']]
    loads = [{k: F(v) for k, v in c.items()} for c in load]
    length, radius = sections[-1]['b'], F(card['root_radius_m'])
    assert sections[0]['a'] == 0 and radius >= 0
    assert all(c['b'] > c['a'] and c['B'] > 0 and c['mu'] > 0 for c in sections)
    assert all(a['b'] == b['a'] for a, b in zip(sections, sections[1:]))
    assert all(0 <= c['a'] < c['b'] <= length and min(c['q0'], c['q1']) >= 0 for c in loads)
    ends = sorted({F(0), length} | {c[k] for c in sections + loads for k in ['a', 'b']})
    out = []
    for a, b in zip(ends, ends[1:]):
        material = next(c for c in sections if c['a'] <= a < b <= c['b'])
        active = [c for c in loads if c['a'] <= a < b <= c['b']]
        assert len(active) <= 1
        if active:
            c = active[0]
            slope = (c['q1'] - c['q0']) / (c['b'] - c['a'])
            q = [c['q0'] - slope * c['a'], slope]
        else:
            q = [F(0)]
        out.append({'a': a, 'b': b, 'B': material['B'], 'mu': material['mu'], 'radius': radius, 'q': q})
    return out
