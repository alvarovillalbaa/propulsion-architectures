"""Strict immutable records and pinned ancestor source files."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER / 'successors/advancing-propeller-v1'
VERSION = 'ae03/curve-compatibility/1.0.0'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(obj):
    if isinstance(obj, Q):
        return str(obj)
    if isinstance(obj, dict):
        return {k: pack(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [pack(v) for v in obj]
    return obj


def encoded(obj):
    return (json.dumps(pack(obj), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, obj):
    raw = encoded(obj)
    if len(raw) > 4194304:
        raise ValueError('4 MiB record cap')
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze pin')
    for base, files in [(HERE, load(HERE / 'freeze.json')['files_sha256']),
                        (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for n, h in files.items():
            p = base / n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != h:
                raise ValueError('frozen source/path: '+n)
    parent = load(PARENT / 'requests.json')['curves']
    if [x for p in load(HERE / 'inputs.json')['pairs'] for x in p['runs']] != [p['id'] for p in parent]:
        raise ValueError('six inherited runs')
    return load(HERE / 'protocol.json')
