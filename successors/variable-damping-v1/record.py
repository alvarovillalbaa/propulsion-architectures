"""Strict records and immutable constant-damping/constitutive source admission."""
from collections import Counter
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae03/variable-damping/1.0.0'
spec = importlib.util.spec_from_file_location('_variable_damping_old_io', HERE.parent/'transient-energy-v1/record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, pack, encoded, digest, decode, load = [getattr(old, k) for k in ['sha', 'pack', 'encoded', 'digest', 'decode', 'load']]
PINS = {
    'transient-energy-v1': {
        'freeze.json': '09ea546202d37fcc26f7c3e1a0b6f4aa361244ce5a23a2811f39644a291d1ae1',
        'protocol.json': 'fb606b3c5f282ead6b91ebe252f501f836d61380b9c8bb87523f792892c3aea2',
        'results/study.json': '25055991f0a8b5b3ecff41924a9da0eac7336c817d2f13b936124972f8ab8f4e',
        'results/audit.json': '7989cc1bb891df2213b820cf5fad966e03a0374762924764b30a5d1c5353ca5e'},
    'kelvin-bending-v1': old.PINS['kelvin-bending-v1']}


def child(base, name):
    path = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base):
        raise ValueError('confined bound path')
    return path


def write(path, obj):
    raw = encoded(obj)
    if len(raw) > 8388608:
        raise ValueError('8MiB canonical report cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, value in mapping.items():
            if sha(child(base, name)) != value:
                raise ValueError('bound source:'+name)
    p = load(HERE/'protocol.json')
    if p['version'] != VERSION:
        raise ValueError('registered version')
    return p


def parents():
    reports = []
    for stage, pins in PINS.items():
        base = OWNER/'successors'/stage
        for name, pin in pins.items():
            if sha(child(base, name)) != pin:
                raise ValueError('parent identity:'+stage+'/'+name)
        s, a = [load(base/n) for n in ['results/study.json', 'results/audit.json']]
        if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or a['counts'] != s['counts']:
            raise ValueError('accepted parent receipt')
        reports.append(s)
    transient, kelvin = reports
    if [len(transient[k]) for k in ['operators', 'families', 'views', 'target_roles']] != [17, 204, 312, 936]:
        raise ValueError('complete old transient cohort')
    if len(kelvin['rows']) != 1872 or len(kelvin['decisions']) != 5616 or transient['source_kelvin_rows_sha256'] != digest(kelvin['rows']) or transient['source_kelvin_decisions_sha256'] != digest(kelvin['decisions']):
        raise ValueError('complete constitutive joins')
    return transient, kelvin


def counts(families, views, targets):
    return {'source_views': 26, 'operator_speed_pairs': 17, 'parameter_rectangles': 12,
        'operator_families': len(families), 'view_parameter_roles': len(views), 'energy_target_roles': len(targets),
        'lyapunov_candidates': sum(len(f['candidates']) for f in families),
        'candidate_target_certificates': sum(len(c['targets']) for f in families for c in f['candidates']),
        'family_statuses': dict(Counter(f['status'] for f in families)), 'view_statuses': dict(Counter(v['status'] for v in views)),
        'target_statuses': dict(Counter(t['status'] for t in targets)),
        'source_kelvin_rows_retained': 1872, 'source_kelvin_decisions_retained': 5616}
