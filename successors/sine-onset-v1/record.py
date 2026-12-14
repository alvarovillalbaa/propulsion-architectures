"""Pinned source admission, isolated legacy kernels and strict bounded records."""
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER / 'successors/load-harmonic-v1'
VERSION = 'ae03/sine-onset/1.0.0'
PINS = {
    'successors/load-harmonic-v1/results/study.json': '37207591a22e6a41ef94387e6c69132319dea39d19568be1e8684e98320bbcda',
    'successors/load-harmonic-v1/results/audit.json': '5b936ad22ebf613bd944cf701f0cc38b2cf3e362a881b01ef4c5153a0d912bd4',
    'successors/bending-dynamics-v1/results/study.json': '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
    'successors/bending-dynamics-v1/results/audit.json': 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca',
    'successors/load-shape-bounds-v1/results/study.json': '5b0a3c861d3594f9874c04ed3e13ece27a0be2bbd108a54f2b0ddb797ea1ff87'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def unique(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique,
        parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def pack(v):
    if isinstance(v, F):
        return str(v)
    if isinstance(v, dict):
        return {k: pack(x) for k, x in v.items()}
    return list(map(pack, v)) if isinstance(v, (list, tuple)) else v


def encoded(v):
    return (json.dumps(pack(v), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, obj):
    raw = encoded(obj)
    assert len(raw) <= 4194304
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


@lru_cache(maxsize=1)
def legacy_io():
    return module('_sine_parent_io', PARENT / 'record.py')


@lru_cache(maxsize=2)
def engine(kind):
    if kind == 'primary':
        return module('_sine_frozen_primary_polynomials', PARENT / 'model.py')
    assert kind == 'audit'
    # Resolve the frozen audit's absolute imports without copying or changing it.
    saved = {n: sys.modules.get(n) for n in ['record', 'driver']}
    try:
        sys.modules['record'] = legacy_io()
        driver = module('_sine_frozen_parent_driver', PARENT / 'driver.py')
        sys.modules['driver'] = driver
        return module('_sine_frozen_independent_quadrature', PARENT / 'audit.py')
    finally:
        for name, value in saved.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


def digest(values):
    return legacy_io().digest(values)


def form_digest(form):
    return digest([v for key in ['B', 'G', 'M'] for row in form[key] for v in row]+form['rhs'])


def parents():
    for n, h in PINS.items():
        assert sha(OWNER / n) == h, n
    old = load(PARENT / 'results/study.json')
    audit = load(PARENT / 'results/audit.json')
    dyn, loads = legacy_io().parents()
    assert old['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == PINS['successors/load-harmonic-v1/results/study.json']
    assert (len(old['views']), len(old['queries']), len(old['trials'])) == (26, 156, 294)
    return old, dyn, loads


def state_identity(st, old):
    assert digest(st['x']) == old['coefficients_sha256']
    assert digest([st['norm2'], st['residual2']]) == old['energy_and_residual_sha256']
    for key, value in [('energy_norm_interval', st['norm2']), ('residual_dual_bound_interval', st['residual2'])]:
        a, b = map(F, old[key])
        assert 0 <= a <= b and a*a <= value <= b*b


def checked(pin):
    assert sha(HERE / 'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, h in mapping.items():
            n = Path(name)
            target = base / n
            assert not n.is_absolute() and '..' not in n.parts and not target.is_symlink() and target.resolve().is_relative_to(base)
            assert sha(target) == h, name
    return load(HERE / 'protocol.json')
