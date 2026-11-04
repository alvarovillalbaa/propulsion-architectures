"""Deterministic serialization and bounded study paths."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = encoded(value)
    target.write_bytes(gzip.compress(raw, mtime=0) if str(target).endswith('.gz') else raw)


def read(path):
    raw = (ROOT / path).read_bytes()
    return json.loads(gzip.decompress(raw) if str(path).endswith('.gz') else raw)


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def bindings():
    paths = [*ROOT.glob('src/**/*.py'), *ROOT.glob('scripts/*.py'),
             *ROOT.glob('component_cards/*.json'), *ROOT.glob('reference_missions/*.json'),
             *ROOT.glob('schemas/*.json'), *ROOT.glob('tests/unit/*.py'),
             ROOT / 'docs/references/model.md', ROOT / 'runtime-lock.json']
    return {str(p.relative_to(ROOT)): sha(p) for p in sorted(paths)}


def compare(a, b, path=''):
    """Cross-interpreter tolerance for floats; all discrete values remain exact."""
    if isinstance(a, float) and isinstance(b, float):
        if abs(a-b) / max(1, abs(a), abs(b)) > 2e-12:
            raise AssertionError((path, a, b))
    elif isinstance(a, dict) and isinstance(b, dict):
        assert a.keys() == b.keys(), path
        for k in a: compare(a[k], b[k], path+'/'+k)
    elif isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)): compare(x, y, path+'/'+str(i))
    else:
        assert type(a) == type(b) and a == b, (path, a, b)
