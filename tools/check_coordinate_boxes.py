"""Complete-report refusals and derived uncertain-coordinate FND artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/coordinate-boxes-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
from analyze_coordinate_boxes import FREEZE, STUDY


def negative(check=False):
    original = record.load(STAGE / 'results/study.json')
    def positive_cycle(d):
        return next(c for f in d['families'] for q in f['queries'] for c in q['order_certificates'] if c['dual_cycle'])
    def gap_query(d):
        from fractions import Fraction as Q
        return next(q for f in d['families'] for q in f['queries'] if Q(q['best_epsilon']) > Q(q['pairwise_optimistic_lower']))
    mutations = [
        ('missing-source-row', lambda d: d['rows'].pop()),
        ('counterfeit-J-box', lambda d: d['observations'][0].update(a='0')),
        ('missing-query', lambda d: d['families'][0]['queries'].pop()),
        ('lost-order-alternative', lambda d: next(f for f in d['families'] if f['order_count'] == 2)['queries'][0]['order_certificates'].pop()),
        ('erased-active-cycle', lambda d: positive_cycle(d).update(dual_cycle=None)),
        ('false-cycle-edge', lambda d: positive_cycle(d)['dual_cycle'][0].__setitem__(2, '100')),
        ('false-coordinate', lambda d: d['families'][0]['queries'][0]['order_certificates'][0]['coordinates'].__setitem__(0, '100')),
        ('pairwise-bound-promoted-to-joint', lambda d: gap_query(d).update(best_epsilon=gap_query(d)['pairwise_optimistic_lower'])),
        ('worst-coordinate-outside-box', lambda d: d['families'][0]['queries'][0]['worst_coordinates'].__setitem__(0, '100')),
        ('false-robust-quantifier', lambda d: d['families'][0]['queries'][0]['budget_decisions'][0].update(status='COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR')),
        ('physical-promotion', lambda d: d['limits'].update(physical_validation=True)),
        ('joint-CT-CP-promotion', lambda d: d['limits'].update(one_shared_CT_CP_coordinate_assignment=True))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(original); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'coordinate_box_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('forgery admitted: '+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY}
    target = OUT / 'coordinate-boxes-negative-reports.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE); receipt = OUT / 'coordinate-boxes-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/coordinate-boxes-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/coordinate-boxes-analysis.json')]
    units = {k: '1' for k in ['advance_ratio', 'coordinate_box', 'thrust_coefficient', 'power_coefficient', 'slope_cap', 'extra_vertical_allowance']}
    def errors(obj):
        out = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            out += [{'code': 'coordinate_box_dimensionless_units', 'path': 'units'}]
        return out
    artifacts, checks = [], []
    for label, path in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:coordinate-boxes:1.0.0:'+label, 'project_id': 'AE-03',
            'artifact_type': 'ConditionalCoordinateBoxCurveEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/coordinate-boxes/'+label+'/1.0.0', 'payload_path': path, 'payload_sha256': record.sha(OWNER / path),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Six exposed published files,106rows and212coefficient observations reused without download or copying. No new measurement, independent specimen or untouched holdout.',
                'Independent closed half-last-digit J/CT/CP printing hypotheses, not instrument uncertainty, calibrated coverage, covariance or a physical metrology model. Slope/error budgets are authored.',
                'Best and worst optima are exact only at six inherited slope caps. Robust compatibility means forall coordinate vectors exists a possibly different function, not one common function for all coordinate errors.',
                'CT and CP use channel-specific coordinate witnesses; a shared coordinate calibration and joint efficiency map are not established. Unknown partial-overlap structures are refused, not approximated.',
                'Independent original-coordinate and graph-cycle certificate checks share the written transform and exact rational arithmetic. No formal proof checker, Reynolds/material attribution, physical RPM-invariance test, native admission, aircraft validity or operating authority. Rights/metrology review remains open.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('coordinate-boxes-'+label+'.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['coordinate_box'] = 'm'
            found = errors(fake); assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'source_datasets_reused_not_reissued': 6, 'new_observation_dataset_claimed': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=['negative', 'contracts']); parser.add_argument('--check', action='store_true')
    args = parser.parse_args(); globals()[args.mode](args.check)
