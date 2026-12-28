"""Exclusive, strict, externally pinned records for the advancing study."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/advancing-propeller/1.0.0'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def loads(raw):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda s: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def load(path): return loads(Path(path).read_bytes())
def encoded(value): return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, value):
    raw = encoded(value)
    if len(raw) > 2097152: raise ValueError('bounded record')
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f: f.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin: raise ValueError('external freeze')
    for base, files in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, h in files.items():
            p = base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != h:
                raise ValueError('frozen path/source:'+n)


def acquisition(pin, freeze):
    p = HERE/'results/acquisition.json'
    if sha(p) != pin: raise ValueError('external acquisition')
    d = load(p); specs = load(HERE/'requests.json')['curves']
    if d['freeze_sha256'] != freeze or [r['id'] for r in d['rows']] != [s['id'] for s in specs]: raise ValueError('source inventory')
    for row, spec in zip(d['rows'], specs, strict=True):
        if row['url'] != spec['url']: raise ValueError('source URL')
        p = HERE/row['body']['path']
        if p.parent != HERE/'raw' or p.is_symlink() or sha(p) != row['body']['sha256'] or p.stat().st_size != row['body']['bytes']:
            raise ValueError('source body')
    return d
