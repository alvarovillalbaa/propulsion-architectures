"""Offline complete source-slot comparison and exact replay."""
import argparse
from collections import Counter
import record
import model


def run(freeze, acquisition):
    record.checked(freeze, acquisition); specs = record.load(record.HERE/'requests.json')['sources']
    rows = record.load(record.HERE/'results/acquisition.json')['rows']; sources = []
    for spec, row in zip(specs, rows, strict=True):
        item = {'id': spec['id'], 'pair': spec['pair'], 'raw_sha256': row['body']['sha256']}
        if row['status'] != 'ACQUIRED':
            sources.append(dict(item, status='SOURCE_UNAVAILABLE', geometry=None, refusal='terminal source admission failure')); continue
        try:
            geometry = model.parse((record.HERE/row['body']['path']).read_bytes(), spec)
            sources.append(dict(item, status='ADMITTED', geometry=geometry, refusal=None))
        except ValueError as e:
            sources.append(dict(item, status='GRAMMAR_REFUSED', geometry=None, refusal=str(e)))
    pairs = []
    for name in dict.fromkeys(s['pair'] for s in specs):
        selected = [s for s in sources if s['pair'] == name]
        if any(s['status'] != 'ADMITTED' for s in selected):
            pairs.append({'pair': name, 'status': 'UNAVAILABLE_SOURCE', 'source_ids': [s['id'] for s in selected]})
        else:
            pairs.append(model.compare(selected[0]['geometry'], selected[1]['geometry'], name))
    return {'version': record.VERSION, 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'source_binding_sha256': record.sha(record.HERE/'source-binding.json'), 'status': 'PASS', 'sources': sources, 'pairs': pairs,
        'counts': {'sources': len(sources), 'source_statuses': dict(Counter(s['status'] for s in sources)),
            'source_rows': sum(len(s['geometry']['rows']) for s in sources if s['geometry'] is not None),
            'pairs': len(pairs), 'pair_statuses': dict(Counter(p['status'] for p in pairs)),
            'comparison_knots': sum(len(p['points']) for p in pairs if p['status'] == 'COMPARED'),
            'comparison_cells': sum(len(p['cells']) for p in pairs if p['status'] == 'COMPARED')},
        'source_exposed_descriptive_analysis': True, 'new_primary_measurements': 0,
        'metrology_or_specimen_correspondence_verified': False, 'physical_validation': False,
        'aerodynamic_or_structural_prediction': False, 'old_static_coefficients_or_mechanics_changed': False, 'operating_authority': 'none'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256'); a = p.parse_args(); path = record.HERE/'results/study.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first study')
    if a.mode == 'replay' and record.sha(path) != a.study_sha256: raise ValueError('external study mismatch')
    result = run(a.freeze_sha256, a.acquisition_sha256)
    if a.mode == 'capture': record.write(path, result)
    elif path.read_bytes() != record.encoded(result): raise ValueError('exact study replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
