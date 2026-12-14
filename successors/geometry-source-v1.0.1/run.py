"""Shared slot driver with distinct frozen scientific kernels and source views."""
import argparse
from collections import Counter
import common
import views

record = common.record


def build(freeze, acquisition, independent=False):
    common.checked(freeze, acquisition)
    specs = record.load(common.ORIGINAL/'requests.json')['sources']; acq = record.load(common.ORIGINAL/'results/acquisition.json')
    parse = views.independent if independent else views.primary
    compare = views.independent_kernel.compare if independent else None
    sources = []
    for spec, row in zip(specs, acq['rows'], strict=True):
        item = {'id': spec['id'], 'pair': spec['pair'], 'raw_sha256': row['body']['sha256']}
        if row['status'] != 'ACQUIRED':
            sources.append(dict(item, status='SOURCE_UNAVAILABLE', geometry=None, separator_source_line=None, refusal='terminal source admission failure')); continue
        try:
            geometry, skipped = parse((common.ORIGINAL/row['body']['path']).read_bytes(), spec)
            sources.append(dict(item, status='ADMITTED', geometry=geometry, separator_source_line=skipped, refusal=None))
        except ValueError as e:
            sources.append(dict(item, status='GRAMMAR_REFUSED', geometry=None, separator_source_line=None, refusal=str(e)))
    pairs = []
    for name in dict.fromkeys(s['pair'] for s in specs):
        selected = [s for s in sources if s['pair'] == name]
        if any(s['status'] != 'ADMITTED' for s in selected):
            pairs.append({'pair': name, 'status': 'UNAVAILABLE_SOURCE', 'source_ids': [s['id'] for s in selected]})
        elif independent:
            pairs.append(compare(selected[0]['geometry']['rows'], selected[1]['geometry']['rows'], name))
        else:
            pairs.append(views.primary_kernel.compare(selected[0]['geometry'], selected[1]['geometry'], name))
    return {'version': common.VERSION, 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'source_binding_sha256': record.sha(common.HERE/'source-binding.json'), 'status': 'PASS', 'sources': sources, 'pairs': pairs,
        'counts': {'sources': len(sources), 'source_statuses': dict(Counter(s['status'] for s in sources)),
            'source_rows': sum(len(s['geometry']['rows']) for s in sources if s['geometry'] is not None), 'pairs': len(pairs),
            'pair_statuses': dict(Counter(p['status'] for p in pairs)), 'comparison_knots': sum(len(p['points']) for p in pairs if p['status'] == 'COMPARED'),
            'comparison_cells': sum(len(p['cells']) for p in pairs if p['status'] == 'COMPARED')},
        'source_exposed_descriptive_analysis': True, 'new_primary_measurements': 0,
        'metrology_or_specimen_correspondence_verified': False, 'physical_validation': False,
        'aerodynamic_or_structural_prediction': False, 'old_static_coefficients_or_mechanics_changed': False, 'operating_authority': 'none'}


def validate(study, freeze, acquisition):
    expected = build(freeze, acquisition, independent=True)
    if study != expected: raise ValueError('complete independent view/Boole comparison')
    n = study['counts']['comparison_cells']
    return {'version': common.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'counts': study['counts'], 'source_numeric_fields_checked': sum(len(r['source_values']) for s in study['sources'] if s['geometry'] for r in s['geometry']['rows']),
        'exact_Boole_moment_integrals': 8*n, 'exact_Boole_discrepancy_integrals': 3*n,
        'original_source_lines_preserved': True, 'primary_physics_invoked_by_audit': False,
        'shared_slot_driver_and_metadata': True, 'additional_GETs_or_raw_copies': 0, 'physical_validation': False}


def main():
    p = argparse.ArgumentParser(); p.add_argument('phase', choices=['study', 'audit']); p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True); p.add_argument('--acquisition-sha256', required=True)
    p.add_argument('--study-sha256'); p.add_argument('--audit-sha256'); a = p.parse_args(); common.checked(a.freeze_sha256, a.acquisition_sha256)
    path = common.HERE/('results/'+a.phase+'.json')
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve corrective first output')
    if a.phase == 'audit' or a.mode == 'replay':
        if record.sha(common.HERE/'results/study.json') != a.study_sha256: raise ValueError('external corrected study mismatch')
    if a.mode == 'replay' and a.phase == 'audit' and record.sha(path) != a.audit_sha256: raise ValueError('external corrected audit mismatch')
    if a.phase == 'study': result = build(a.freeze_sha256, a.acquisition_sha256)
    else: result = dict(validate(record.load(common.HERE/'results/study.json'), a.freeze_sha256, a.acquisition_sha256), study_sha256=a.study_sha256)
    if a.mode == 'capture': record.write(path, result)
    elif path.read_bytes() != record.encoded(result): raise ValueError('corrective byte-exact replay')
    print({'phase': a.phase, 'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
