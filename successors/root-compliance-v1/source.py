"""Pinned stationary source observations and a separately named interval kernel."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'torsion-observation-v1'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


parent = module('root_stationary_source', PARENT / 'study.py')
arithmetic = module('root_directed_arithmetic', HERE.parent / 'spinning-torsion-v1/intervals.py')
I = arithmetic.I


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError('duplicate JSON key')
            out[key] = value
        return out
    return json.loads(path.read_bytes(), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def checked():
    contract = load(HERE / 'source-contract.json')
    for name, metadata in contract['files'].items():
        path = OWNER / name
        if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink():
            raise ValueError('unconfined source')
        if not path.resolve().is_relative_to(OWNER):
            raise ValueError('source escapes owner')
        if sha(path) != metadata['sha256'] or path.stat().st_size != metadata['bytes']:
            raise ValueError('source drift: ' + name)
    card, settings, *_ = parent.checked(contract['parent_freeze_sha256'])
    report = load(PARENT / 'results/study.json')
    audit = load(PARENT / 'results/independent.json')
    if audit['status'] != 'PASS' or audit['study_sha256'] != sha(PARENT / 'results/study.json'):
        raise ValueError('stationary source audit not admitted')
    section = [s for s in report['sections'] if s['terms'] == 128]
    readings = [r for r in report['torsional_predictions'] if r['terms'] == 128]
    if len(section) != 1 or len(readings) != 3:
        raise ValueError('full source stationary matrix required')
    return card, section[0], readings

