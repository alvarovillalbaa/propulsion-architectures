"""Complete-report corruption refusals and explicitly derived FND exchanges."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/curve-compatibility-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
from analyze_curve_compatibility import FREEZE, STUDY


def negative(check=False):
    original = record.load(STAGE / 'results/study.json')
    mutations = [
        ('missing-source-row', lambda d: d['rows'].pop()),
        ('edited-source-interval', lambda d: d['observations'][0].update(lower='0')),
        ('missing-family', lambda d: d['families'].pop()),
        ('family-source-drop', lambda d: d['families'][0]['observation_ids'].pop()),
        ('hull-gap', lambda d: d['families'][0]['curve'][0].update(L_lo='1')),
        ('missing-infinite-tail', lambda d: d['families'][0]['curve'].pop()),
        ('false-active-line', lambda d: d['families'][0]['curve'][0].update(a='1')),
        ('false-primal', lambda d: d['families'][0]['samples'][0]['values'].__setitem__(0, '100')),
        ('missing-budget', lambda d: d['families'][0]['budgets'].pop()),
        ('impossible-promotion', lambda d: next(q for f in d['families'] for q in f['budgets'] if q['status'] == 'IMPOSSIBLE_FOR_ANY_L').update(status='FEASIBLE_WITH_FINITE_L', minimum_L='0', values=[])),
        ('erased-pooling-cost', lambda d: next(q for q in d['pooling_comparisons'] if q['pooling_extra'] != '0').update(pooling_extra='0')),
        ('physical-promotion', lambda d: d['limits'].update(physical_validation=True))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(original); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'curve_compatibility_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('forgery admitted: '+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY}
    path = OUT / 'curve-compatibility-negative-reports.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    receipt = OUT / 'curve-compatibility-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/curve-compatibility-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/curve-compatibility-analysis.json')]
    units = {k: '1' for k in ['advance_ratio', 'thrust_coefficient', 'power_coefficient', 'slope_cap', 'extra_vertical_allowance']}
    def errors(obj):
        out = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            out += [{'code': 'curve_compatibility_dimensionless_units', 'path': 'units'}]
        return out
    artifacts, checks = [], []
    for label, path in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:curve-compatibility:1.0.0:'+label, 'project_id': 'AE-03',
            'artifact_type': 'RegularityConditionalCurveEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/curve-compatibility/'+label+'/1.0.0', 'payload_path': path, 'payload_sha256': record.sha(OWNER / path),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Six exposed published tables and106rows reused in place; no new measurement, download, untouched holdout or authenticated shared specimen.',
                'Printed J centers are fixed mathematical coordinates. CT/CP half-last-digit intervals are conditional printing boxes, not physical uncertainty. No J-coordinate uncertainty, covariance, eta coupling or metrology error is included.',
                'The Lipschitz/nonincreasing families, slope caps and absolute vertical budgets are authored assumptions. Sharp feasibility applies to the written function class on the union support only, not Reynolds/material causality or empirical RPM-invariance validation.',
                'Continuous affine-envelope certificates and independent path primals share the written theorem and exact rational arithmetic. No formal proof checker or independent physical replication.',
                'Source redistribution rights remain unresolved. No native component-map admission, aircraft/material inference, hardware, certification or operating authority. FND validates payload identity and structure only.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('curve-compatibility-'+label+'.artifact.json')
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
                fake['units']['slope_cap'] = 'W'
            found = errors(fake); assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'source_datasets_reused_not_reissued': 6, 'new_observation_dataset_claimed': False,
        'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=['negative', 'contracts']); parser.add_argument('--check', action='store_true')
    args = parser.parse_args(); globals()[args.mode](args.check)
