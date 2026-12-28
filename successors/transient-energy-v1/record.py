"""Strict exclusive records, immutable parent admission and path confinement."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/transient-energy/1.0.0'
PINS = {
    'kelvin-bending-v1': {
        'freeze.json': '2f566aed630e8f2ae57784971caf575655210ddbcb26d52de19a96f9d64ad088',
        'protocol.json': '7bbb6a81c8b02d4dda13953ab0aa32de48c4460be9b10468e3a7eff53c427fea',
        'results/study.json': '1a263d5becf38640eb7713831747d47f41a0ad6e1f097f41260f09c9a4b9859b',
        'results/audit.json': '0f0db7a8982efb56ec22bb3241978b7408e3a0ce7b05643c72d3eb225b15ac15'},
    'bending-dynamics-v1': {
        'freeze.json': 'c4a38b0332b72183fda7373af45795c20bb4cac55e1ac50aa8ed1fb47832cb63',
        'protocol.json': '61f0cc0b0c85b5056838f3fd931c5fe344d3c312296c59fb5bd4afd654f24dc1',
        'results/study.json': '64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc',
        'results/audit.json': 'bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca'}}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (list, tuple)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def decode(raw):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(path.read_bytes())


def child(base, name):
    p = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or p.is_symlink() or not p.resolve().is_relative_to(base):
        raise ValueError('bound path:'+str(name))
    return p


def write(path, value):
    raw = encoded(value)
    if len(raw) > 4194304:
        raise ValueError('4MiB record cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, v in mapping.items():
            if sha(child(base, n)) != v:
                raise ValueError('bound source:'+n)
    return load(HERE/'protocol.json')


def parents():
    reports = {}
    for stage, pins in PINS.items():
        base = OWNER/'successors'/stage
        for n, v in pins.items():
            if sha(child(base, n)) != v:
                raise ValueError('parent identity:'+stage+'/'+n)
        s, a = [load(base/n) for n in ['results/study.json', 'results/audit.json']]
        counts = a['counts'] if stage == 'kelvin-bending-v1' else a['summary']
        if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or counts != s['counts']:
            raise ValueError('accepted parent:'+stage)
        reports[stage] = s
    k, b = [reports[n] for n in PINS]
    if (len(k['rows']), len(k['decisions']), len(k['operators']), len(b['views']), len(b['operators'])) != (1872, 5616, 17, 26, 17):
        raise ValueError('complete source cohort')
    return k, b
