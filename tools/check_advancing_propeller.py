"""Complete report refusals and source-bound FND exchanges for advancing data."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; STAGE = OWNER/'successors/advancing-propeller-v1'; OUT = OWNER/'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
FREEZE = 'eb20af7873f14b29d1e8d7e6acf9a18a6452c4420115fb8cc8fb28535b988c50'
ACQUISITION = '28032b684ce649dca3841d0f530d1e1ba4a9d6bc509c4cc2c0e043c6cda57f6f'


def negative(check=False):
    original = record.load(STAGE/'results/study.json'); audit.verify(original, FREEZE, ACQUISITION)
    mutations = [('missing-curve', lambda d: d['curves'].pop()), ('missing-row', lambda d: d['curves'][0]['rows'].pop()),
        ('missing-cell', lambda d: d['curves'][0]['cells'].pop()), ('coefficient-efficiency', lambda d: d['curves'][0]['rows'][0].update(eta_from_printed_coefficients='0')),
        ('rounding-claim', lambda d: d['curves'][0]['rows'][0].update(rounding_compatible=False)),
        ('negative-thrust-promotion', lambda d: d['curves'][0]['rows'][-1].update(regime='PROPULSIVE')),
        ('ideal-power', lambda d: d['curves'][0]['rows'][0].update(ideal_CP=['0', '0'])),
        ('interpolation-coefficients', lambda d: d['curves'][0]['cells'][0]['coefficients'].__setitem__(0, '0')),
        ('domain-expansion', lambda d: d['curves'][0]['cells'][0]['domain'].__setitem__(0, '0')),
        ('false-maximum', lambda d: d['curves'][0]['interpolant_peak'].update(eta=['1', '1'])),
        ('boundary-erasure', lambda d: d['curves'][3]['interpolant_peak'].update(at_observed_support_boundary=False)),
        ('physical-promotion', lambda d: d.update(physical_uncertainty_bounds=True))]
    checks = []
    for label, mutate in mutations:
        obj = copy.deepcopy(original); mutate(obj)
        try: audit.verify(obj, FREEZE, ACQUISITION)
        except (AssertionError, ValueError, KeyError, ArithmeticError) as e:
            checks.append({'case': label, 'rejected': True, 'exception_type': type(e).__name__})
        else: raise AssertionError('forgery accepted:'+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': record.sha(STAGE/'results/study.json'), 'primary_physics_or_study_imported': False}
    path = OUT/'advancing-propeller-negative-reports.json'
    if check: assert path.read_bytes() == record.encoded(result)
    else: record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE); source = record.acquisition(ACQUISITION, FREEZE); study = record.load(STAGE/'results/study.json')
    receipt = OUT/'advancing-propeller-fnd.json'; created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/advancing-propeller-v1/'
    payloads = [(row['id'], prefix+row['body']['path'], 'literature') for row in source['rows']]
    payloads += [(label, path, 'derived') for label, path in [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('acquisition', prefix+'results/acquisition.json'), ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-19/advancing-propeller-analysis.json')]]
    artifacts = []; datasets = []; checks = []; by_id = {}
    limitations = ['Source-exposed published coefficient tables; no untouched holdout, new measurements or authenticated specimen identities.',
        'All quantities are dimensionless; arithmetic interpolation and printed-rounding boxes do not bound physical uncertainty or identify a physical optimum.',
        'No material/geometry admission, Reynolds attribution, installed-system prediction, certification or operating authority. Source redistribution rights unresolved.',
        'FND validates declared structure and payload integrity; independent scientific checks are recorded separately.']
    def errors(obj, kind):
        found = validate(obj, kind, root=OWNER)+verify_payloads(obj, root=OWNER)
        if kind == 'artifact' and any(v != '1' for v in obj['units'].values()): found += [{'code': 'reduced_unit_required', 'path': 'units'}]
        return found
    for label, payload, evidence in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:advancing-propeller:1.0.0:'+label, 'project_id': 'AE-03', 'artifact_type': 'AdvancingPropellerEvidence',
            'producer_version': 'sha256:'+FREEZE, 'payload_schema': 'ae03/advancing-propeller/'+label+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER/payload), 'units': {'advance_ratio': '1', 'thrust_coefficient': '1', 'power_coefficient': '1', 'propulsive_efficiency': '1'},
            'evidence_class': evidence, 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+ACQUISITION], 'parent_artifact_ids': []}, 'limitations': limitations}
        assert not errors(obj, 'artifact'), errors(obj, 'artifact')
        path = OUT/('advancing-propeller-'+label+'.artifact.json')
        if check: assert path.read_bytes() == record.encoded(obj)
        else: record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)}); by_id[label] = obj
        for kind in ['hash', 'producer', 'units']:
            d = copy.deepcopy(obj)
            if kind == 'hash': d['payload_sha256'] = '0'*64
            elif kind == 'producer': d['producer_version'] = 'main'
            else: d['units']['propulsive_efficiency'] = 'W'
            found = errors(d, 'artifact'); assert found
            checks.append({'id': label, 'kind': 'artifact', 'tamper': kind, 'rejected': True, 'structured_errors': found})
    for spec, src, curve in zip(record.load(STAGE/'requests.json')['curves'], source['rows'], study['curves'], strict=True):
        assert curve['status'] == 'PROCESSED'; artifact = by_id[src['id']]
        obj = {'schema_version': '0.1.0', 'dataset_id': 'AE-03:advancing-propeller:1.0.0:dataset:'+src['id'], 'project_id': 'AE-03',
            'payload': {'artifact_id': artifact['artifact_id'], 'sha256': artifact['payload_sha256'], 'hash_scope': 'payload', 'locator': artifact['payload_path']},
            'source_url': spec['url'], 'source_version': 'Volume1-Version3;sha256:'+src['body']['sha256'], 'accessed_on': '2026-11-19', 'evidence_class': 'literature',
            'rights': {'status': 'unresolved', 'basis': 'Public download observed; no redistribution license established.', 'allowed_uses': [], 'redistribution': 'requires_review'},
            'sensitivity': 'public_nonpersonal', 'row_count': len(curve['rows']), 'splits': [{'name': 'source_exposed_descriptive', 'record_ids': [src['id']+':line:'+str(p['line']) for p in curve['rows']]}],
            'split_policy': {'grouping_key': 'source_file_and_line_locator;not_physical_specimen', 'time_policy': 'J ordering is not chronology or independent replication.',
                'deduplication_policy': 'Strict increasing printed J per file; repeated nominal labels do not identify specimens.', 'holdout_access_policy': 'All selected tables were exposed before freeze; no untouched holdout claimed.'},
            'parent_dataset_ids': [], 'limitations': limitations}
        assert not errors(obj, 'dataset'), errors(obj, 'dataset')
        path = OUT/('advancing-propeller-'+src['id']+'.dataset.json')
        if check: assert path.read_bytes() == record.encoded(obj)
        else: record.write(path, obj)
        datasets.append({'path': path.name, 'sha256': record.sha(path), 'source_rows': len(curve['rows'])})
        for kind in ['hash', 'row-count', 'duplicate-locator']:
            d = copy.deepcopy(obj)
            if kind == 'hash': d['payload']['sha256'] = '0'*64
            elif kind == 'row-count': d['row_count'] += 1
            else: d['splits'][0]['record_ids'][1] = d['splits'][0]['record_ids'][0]
            found = errors(d, 'dataset'); assert found, kind
            checks.append({'id': src['id'], 'kind': 'dataset', 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'datasets': datasets, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'source_row_locators': sum(d['source_rows'] for d in datasets), 'physical_specimen_count_claimed': False, 'new_observation_dataset_claimed': False, 'FND_source_changed': False}
    if check: assert receipt.read_bytes() == record.encoded(result)
    else: record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'datasets': len(datasets), 'structured_tamper_refusals': len(checks), 'source_row_locators': result['source_row_locators']})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'contracts']); p.add_argument('--check', action='store_true'); a = p.parse_args()
    globals()[a.mode](a.check)
