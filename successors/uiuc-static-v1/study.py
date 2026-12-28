"""Exclusive complete three-sweep coefficient comparison."""
import argparse
import record
import model

def run(pin, acquisition_sha):
    record.checked(pin); path = record.HERE/'results/acquisition.json'
    if record.sha(path) != acquisition_sha: raise ValueError('external acquisition hash')
    acquired = record.load(path); requests = record.load(record.HERE/'requests.json'); curves = []
    if acquired['status'] != 'PASS' or len(acquired['rows']) != 3: raise ValueError('all three acquired sources required')
    for new, spec in zip(acquired['rows'], requests['curves'], strict=True):
        if new['id'] != spec['id'] or new['url'] != spec['url']: raise ValueError('registered curve identity')
        path = record.HERE/new['body']['path']
        if path.parent != record.HERE/'raw' or record.sha(path) != new['body']['sha256']: raise ValueError('raw source hash/path')
        try: value = model.curve(path.read_bytes())
        except (ValueError, UnicodeError) as exc: value = {'status': 'RETAINED_SOURCE_DOMAIN_REFUSAL', 'reason': str(exc)}
        curves.append({'id': spec['id'], 'raw_sha256': record.sha(path), **value})
    return {'version': record.VERSION, 'freeze_sha256': pin, 'acquisition_sha256': acquisition_sha, 'status': 'PASS' if all(c['status'] == 'PASS' for c in curves) else 'INCOMPLETE',
        'curves': curves, 'source_evidence_class': 'published_measurements', 'new_primary_measurements': 0, 'globally_untouched_holdout': False,
        'independent_specimen_or_lot_validation': False, 'physical_uncertainty_enclosed': False, 'material_or_rotor_qualification': False,
        'original_system_or_mechanics_model_changed': False, 'operating_authority': 'none'}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=('capture', 'replay')); p.add_argument('--freeze-sha256', required=True); p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256'); a = p.parse_args()
    path = record.HERE/'results/study.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first scientific capture')
    if a.mode == 'replay' and record.sha(path) != a.study_sha256: raise ValueError('external study pin')
    value = run(a.freeze_sha256, a.acquisition_sha256)
    if a.mode == 'capture': record.write(path, value)
    elif path.read_bytes() != record.encoded(value): raise ValueError('byte-exact study replay')
    print({'status': value['status'], 'sha256': record.sha(path), 'mode': a.mode})
    if value['status'] != 'PASS': raise SystemExit(1)
