"""Strict immutable mechanics cards and a separately labelled source benchmark."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/bending-dynamics/1.0.0'
PINS = {'load-shape-bounds-v1': '5b0a3c861d3594f9874c04ed3e13ece27a0be2bbd108a54f2b0ddb797ea1ff87',
    'spin-load-order-v1': '4b25a6732680b1efbe035e11feedc7bada5c7d9b03d2b7414529651539516296',
    'graded-rotating-v1': '8b72fb768f5d76f094cf85e5be277257b8e2037da589170b33876f99bd56ccca'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def decode(raw):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(path.read_bytes())


def exclusive(path, obj):
    raw = encoded(obj)
    if len(raw) > 4194304:
        raise ValueError('4MiB output cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze differs')
    for base, values in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, h in values.items():
            target = base / name
            if Path(name).is_absolute() or '..' in Path(name).parts or target.is_symlink() or not target.resolve().is_relative_to(base) or sha(target) != h:
                raise ValueError('source identity/path differs:' + name)
    return load(HERE / 'protocol.json')


def parents():
    out = {}
    for stage, h in PINS.items():
        path = OWNER / 'successors' / stage / 'results/study.json'
        if sha(path) != h:
            raise ValueError('parent report differs')
        out[stage] = load(path)
    return out
