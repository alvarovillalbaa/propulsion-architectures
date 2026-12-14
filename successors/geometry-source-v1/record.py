"""Strict exact records and exclusive source-bound outputs."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent; OWNER = HERE.parents[1]; VERSION = 'ae03/geometry-source/1.0.0'


def pack(x):
    if isinstance(x, Q): return {'$q': str(x)}
    if isinstance(x, dict): return {k: pack(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [pack(v) for v in x]
    return x


def unpack(x):
    if isinstance(x, dict): return Q(x['$q']) if set(x) == {'$q'} else {k: unpack(v) for k, v in x.items()}
    return [unpack(v) for v in x] if isinstance(x, list) else x


def load(path):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return unpack(json.loads(Path(path).read_bytes(), object_pairs_hook=pairs,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON:'+x))))


def encoded(x): return (json.dumps(pack(x), sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(path, value):
    raw = encoded(value)
    if len(raw) > 4194304: raise ValueError('4MiB output cap')
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f: f.write(raw)


def confined(base, name):
    p = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or p.is_symlink() or not p.resolve().is_relative_to(base):
        raise ValueError('unconfined path')
    return p


def checked(pin, acquisition=None):
    if sha(HERE/'freeze.json') != pin: raise ValueError('external freeze mismatch')
    for base, files in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, h in files.items():
            if sha(confined(base, n)) != h: raise ValueError('bound source drift:'+n)
    if acquisition is not None:
        if sha(HERE/'results/acquisition.json') != acquisition: raise ValueError('external acquisition mismatch')
        acq = load(HERE/'results/acquisition.json')
        if acq['freeze_sha256'] != pin: raise ValueError('acquisition freeze mismatch')
        specs = load(HERE/'requests.json')['sources']
        if [(r['id'], r['url']) for r in acq['rows']] != [(r['id'], r['url']) for r in specs]: raise ValueError('source order/identity')
        for row in acq['rows']:
            body = row['body']; p = confined(HERE, body['path'])
            if sha(p) != body['sha256'] or p.stat().st_size != body['bytes']: raise ValueError('raw source drift')
    return load(HERE/'protocol.json')
