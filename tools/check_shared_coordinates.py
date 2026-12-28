"""Complete-report mutation refusals and derived shared-coordinate FND artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/shared-coordinates-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
from analyze_shared_coordinates import FREEZE, STUDY


def negative(check=False):
    original = record.load(STAGE / 'results/study.json')
    def positive(d):
        return next(c for f in d['families'] for q in f['queries'] for c in q['order_certificates'] if c['dual'])
    def span(d):
        return next(c for f in d['families'] for q in f['queries'] for c in q['order_certificates'] if c['dual'] and c['dual']['kind'] == 'SPAN')
    mutations = [
        ('missing-source-row', lambda d: d['rows'].pop()),
        ('edited-CP-source-box', lambda d: d['points'][0]['channels']['CP'].__setitem__(0, '100')),
        ('missing-family', lambda d: d['families'].pop()),
        ('missing-shared-order', lambda d: next(f for f in d['families'] if f['order_count'] == 2)['queries'][0]['order_certificates'].pop()),
        ('false-shared-coordinate', lambda d: d['families'][0]['queries'][0]['order_certificates'][0]['coordinates'].__setitem__(0, '100')),
        ('false-second-channel-primal', lambda d: d['families'][0]['queries'][0]['order_certificates'][0]['values']['CP'].__setitem__(0, '100')),
        ('erased-lower-proof', lambda d: positive(d).update(dual=None)),
        ('false-span-gap-count', lambda d: span(d)['dual'].update(gap_count=100)),
        ('false-joint-robust-decision', lambda d: d['families'][0]['queries'][0]['budget_decisions'][0].update(status='COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR')),
        ('false-independent-baseline', lambda d: d['families'][0]['queries'][0].update(independent_best='100')),
        ('physical-calibration-promotion', lambda d: d['limits'].update(physical_coordinate_calibration=True)),
        ('erased-authored-positive-penalty', lambda d: d['authored_counterexamples'][0]['order_certificate'].update(epsilon='0'))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(original); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'shared_coordinate_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('forgery admitted: '+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY}
    target = OUT / 'shared-coordinates-negative-reports.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE); receipt = OUT / 'shared-coordinates-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/shared-coordinates-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/shared-coordinates-analysis.json')]
    units = {k: '1' for k in ['shared_advance_ratio', 'thrust_coefficient', 'power_coefficient', 'common_slope_cap', 'common_vertical_allowance']}
    def errors(obj):
        out = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            out += [{'code': 'shared_coordinate_dimensionless_units', 'path': 'units'}]
        return out
    artifacts, checks = [], []
    for label, path in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:shared-coordinates:1.0.0:'+label, 'project_id': 'AE-03',
            'artifact_type': 'ConditionalSharedCTCPCoordinateEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/shared-coordinates/'+label+'/1.0.0', 'payload_path': path, 'payload_sha256': record.sha(OWNER / path),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Same six exposed files,106rows and212coefficient observations reused in place. No new sample,download,untouched holdout or authenticated shared specimen.',
                'One model coordinate per row is shared across CT and CP. This is not a physical apparatus calibration. Independent closed half-last-digit printing boxes are conditional hypotheses,not instrument metrology,covariance or calibrated error coverage.',
                'Both channels use the same authored dimensionless slope cap and absolute budget; no physical channel weighting or eta constraint is imposed. Exact results cover only six inherited caps and two common shape classes.',
                'All108published-source queries have zero extra sharing penalty; this null result is finite-data/model-specific. The same authored three-row fixture has a positive1/4penalty in both shape classes and is not physical confirmation.',
                'Independent original-coordinate and path/floor certificate checks share the written interval-extension theory,rational arithmetic and parent scalar proof results. No formal proof checker,physical RPM/Reynolds/material attribution,native map admission,aircraft validation or operating authority. Rights/metrology review remains open.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('shared-coordinates-'+label+'.artifact.json')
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
                fake['units']['shared_advance_ratio'] = 'm'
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
