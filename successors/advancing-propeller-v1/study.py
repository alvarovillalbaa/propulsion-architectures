"""Offline processing of every registered source, including signed rows."""
import argparse
from collections import Counter
import model
import record


def build(freeze, acquisition):
    record.checked(freeze); data = record.acquisition(acquisition, freeze)
    pi = model.pi_box(); curves = []
    for spec, source in zip(record.load(record.HERE/'requests.json')['curves'], data['rows'], strict=True):
        out = {'id': spec['id'], 'label': spec['label'], 'RPM_label': spec['RPM_label'], 'body_sha256': source['body']['sha256']}
        if source['status'] != 'ACQUIRED': out.update(status='UNAVAILABLE_SOURCE', reason=source['status'])
        else:
            try: out.update(status='PROCESSED', **model.curve(model.parse((record.HERE/source['body']['path']).read_bytes()), pi))
            except ValueError as e: out.update(status='PARSE_REFUSAL', reason=str(e))
        curves.append(out)
    points = [p for c in curves for p in c.get('rows', [])]; cells = [p for c in curves for p in c.get('cells', [])]
    return model.pack({'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'acquisition_sha256': acquisition,
        'pi': pi, 'curves': curves, 'counts': {'registered_curves': len(curves), 'curve_statuses': dict(Counter(c['status'] for c in curves)),
            'rows': len(points), 'regimes': dict(Counter(p['regime'] for p in points)), 'rounding_compatible': dict(Counter(str(p['rounding_compatible']) for p in points)),
            'ideal_gap_statuses': dict(Counter(p['ideal_gap_status'] for p in points)), 'cells': len(cells), 'cell_statuses': dict(Counter(c['status'] for c in cells)),
            'interior_maximum_certificates': sum(c['kind'] == 'INTERIOR_MAXIMUM' for cell in cells for c in cell['candidates']),
            'support_boundary_global_maxima': sum(c.get('interpolant_peak') is not None and c['interpolant_peak']['at_observed_support_boundary'] for c in curves)},
        'new_measurements': 0, 'physical_uncertainty_bounds': False, 'untouched_holdout': False, 'specimen_identity_authenticated': False,
        'geometry_or_material_inferred': False, 'operating_authority': 'none'})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--acquisition-sha256', required=True); p.add_argument('--study-sha256'); a = p.parse_args()
    obj = build(a.freeze_sha256, a.acquisition_sha256); target = record.HERE/'results/study.json'
    if a.mode == 'capture': record.write(target, obj)
    elif record.sha(target) != a.study_sha256 or target.read_bytes() != record.encoded(obj): raise ValueError('exact study replay')
    print({'status': 'PASS', 'mode': a.mode, 'sha256': record.sha(target), 'counts': obj['counts']})
