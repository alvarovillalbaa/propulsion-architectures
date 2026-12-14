"""Exclusive bounded records and pinned parent admission."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/forced-approach/1.0.0'
spec = importlib.util.spec_from_file_location('_forced_record_io', HERE.parent/'transient-energy-v1/record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, pack, encoded, digest, decode, load, child = [getattr(old, n) for n in ['sha', 'pack', 'encoded', 'digest', 'decode', 'load', 'child']]
PINS = {**old.PINS, 'transient-energy-v1': {
    'freeze.json': '09ea546202d37fcc26f7c3e1a0b6f4aa361244ce5a23a2811f39644a291d1ae1',
    'protocol.json': 'fb606b3c5f282ead6b91ebe252f501f836d61380b9c8bb87523f792892c3aea2',
    'results/study.json': '25055991f0a8b5b3ecff41924a9da0eac7336c817d2f13b936124972f8ab8f4e',
    'results/audit.json': '7989cc1bb891df2213b820cf5fad966e03a0374762924764b30a5d1c5353ca5e'}}


def write(path, value):
    raw = encoded(value)
    if len(raw) > 8388608:
        raise ValueError('8MiB record cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, value in mapping.items():
            if sha(child(base, name)) != value:
                raise ValueError('bound source:'+name)
    return load(HERE/'protocol.json')


def parents():
    reports = {}
    for stage, pins in PINS.items():
        base = OWNER/'successors'/stage
        for name, value in pins.items():
            if sha(child(base, name)) != value:
                raise ValueError('parent identity:'+stage+'/'+name)
        s, a = [load(base/name) for name in ['results/study.json', 'results/audit.json']]
        counts = a['summary'] if stage == 'bending-dynamics-v1' else a['counts']
        if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or counts != s['counts']:
            raise ValueError('accepted parent:'+stage)
        reports[stage] = s
    k, e, b = [reports[n] for n in ['kelvin-bending-v1', 'transient-energy-v1', 'bending-dynamics-v1']]
    if (len(k['rows']), len(k['decisions']), len(e['families']), len(b['views'])) != (1872, 5616, 204, 26):
        raise ValueError('complete source cohort')
    if e['source_kelvin_rows_sha256'] != digest(k['rows']) or e['source_kelvin_decisions_sha256'] != digest(k['decisions']) or e['source_views_sha256'] != digest(b['views']):
        raise ValueError('transitive source parity')
    return k, e, b
