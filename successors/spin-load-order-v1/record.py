"""Pinned IO for a theorem and reused continuum interval consequences."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/spin-load-order/1.0.0'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_float=str,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def exclusive(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(obj))


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze differs')
    frozen = load(HERE/'freeze.json')
    if frozen['version'] != VERSION:
        raise ValueError('version differs')
    for name, digest in frozen['files_sha256'].items():
        p = Path(name)
        if p.is_absolute() or '..' in p.parts or (HERE/p).is_symlink() or sha(HERE/p) != digest:
            raise ValueError('frozen file differs:' + name)
    for name, digest in load(HERE/'source-binding.json')['owner_files'].items():
        if sha(OWNER/name) != digest:
            raise ValueError('earlier owner source differs:' + name)
    return load(HERE/'protocol.json')
