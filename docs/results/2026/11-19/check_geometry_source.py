"""Guard independent execution, reject reports and validate raw FND contracts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent; OWNER = OUT.parents[3]; ROOT = OWNER.parent; STAGE = OWNER/'successors/geometry-source-v1.0.1'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(ROOT/'research-contracts/src'))
import common
import run
import views
record = common.record
FREEZE = 'bfb46578f28491376e84174ac1b76df9408f3a0237cf64e17f9815dcc23a4857'
ACQUISITION = '9b517417beac19c2e3ec150efce281fe302c0dcc55c17a7107e1e3a3e8f6cc68'


def negative(check=False):
    source = record.load(STAGE/'results/study.json')
    # Imported primary functions are replaced in memory only. Audit must still pass.
    def forbidden(*args, **kwargs): raise AssertionError('audit invoked primary scientific code')
    views.primary = forbidden; views.primary_kernel.parse = forbidden; views.primary_kernel.compare = forbidden
    run.validate(source, FREEZE, ACQUISITION)
    mutations = [
        ('missing-source', lambda d: d['sources'].pop()),
        ('source-number', lambda d: d['sources'][0]['geometry']['rows'][0].update(y=record.Q(1))),
        ('source-line', lambda d: d['sources'][1]['geometry']['rows'][0].update(line=28)),
        ('missing-knot', lambda d: d['pairs'][0]['points'].pop()),
        ('signed-difference', lambda d: d['pairs'][0]['points'][0].update(difference=record.Q(0))),
        ('crossing', lambda d: next(c for c in d['pairs'][0]['cells'] if c['interior_zero'] is not None).update(interior_zero=None)),
        ('moment', lambda d: d['pairs'][0]['moments']['apc'].__setitem__(2, record.Q(0))),
        ('absolute-integral', lambda d: d['pairs'][0].update(absolute_integral=record.Q(0))),
        ('uniform-allowance', lambda d: d['pairs'][0].update(minimum_equal_per_source_allowance=record.Q(0))),
        ('physical-promotion', lambda d: d.update(physical_validation=True)),
        ('count', lambda d: d['counts'].update(source_rows=206)),
        ('wrong-freeze', lambda d: d.update(freeze_sha256='0'*64))]
    checks = []
    for name, mutate in mutations:
        d = copy.deepcopy(source); mutate(d)
        try: run.validate(d, FREEZE, ACQUISITION)
        except ValueError as e: checks.append({'case': name, 'rejected': True, 'reason': str(e)})
        else: raise AssertionError('accepted report corruption:'+name)
    result = {'status': 'PASS', 'checker_sha256': record.sha(Path(__file__)), 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'audit_passed_with_primary_scientific_functions_replaced_by_refusals': True, 'shared_slot_driver_and_metadata': True,
        'study_sha256': record.sha(STAGE/'results/study.json')}
    path = OUT/'geometry-source-negative-reports.json'
    if check: assert path.read_bytes() == record.encoded(result)
    else: record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'primary_invocation_guard': 'PASS'})


def fnd(check=False):
    from research_contracts import validate, verify_payloads
    common.checked(FREEZE, ACQUISITION)
    def errors(obj, kind): return validate(obj, kind, root=OWNER)+verify_payloads(obj, root=OWNER)
    receipt = OUT/'geometry-source-fnd.json'; created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = [('original-freeze', 'successors/geometry-source-v1/freeze.json'), ('freeze', 'successors/geometry-source-v1.0.1/freeze.json'),
        ('source-binding', 'successors/geometry-source-v1.0.1/source-binding.json'), ('acquisition', 'successors/geometry-source-v1/results/acquisition.json'),
        ('study', 'successors/geometry-source-v1.0.1/results/study.json'), ('audit', 'successors/geometry-source-v1.0.1/results/audit.json'),
        ('analysis', 'docs/results/2026/11-19/geometry-source-analysis.json')]
    sources = record.load(STAGE/'results/study.json')['sources']; specs = record.load(common.ORIGINAL/'requests.json')['sources']
    raw_rows = record.load(common.ORIGINAL/'results/acquisition.json')['rows']
    payloads += [('raw-'+r['id'], 'successors/geometry-source-v1/'+r['body']['path']) for r in raw_rows]
    envelopes = []; checks = []; ids = {}
    limits = ['Published geometry tables were exposed before local analysis; no untouched holdout or new physical measurement.',
        'UIUC is approximately digitized; APC declares manufacturer geometry conventions and simulation metadata. No specimen,lot,revision or angle-datum correspondence is authenticated.',
        'Exact interpolant moments and discrepancy allowances are not true-geometry uncertainty,design-change attribution,aerodynamic loads,material properties or qualification.',
        'Raw source redistribution rights remain unresolved. FND validates structure and retained bytes,not physical truth or publication rights.']
    for label, payload in payloads:
        aid = 'AE-03:geometry-source:1.0.1:'+label; ids[label] = aid
        obj = {'schema_version': '0.1.0', 'artifact_id': aid, 'project_id': 'AE-03', 'artifact_type': 'GeometrySourceEvidence',
            'producer_version': 'sha256:'+FREEZE, 'payload_schema': 'ae03/geometry-source/'+label+'/1.0.1',
            'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': {'radial_ratio': '1', 'chord_ratio': '1'},
            'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+ACQUISITION], 'parent_artifact_ids': []}, 'limitations': limits}
        assert not errors(obj, 'artifact'), (label, errors(obj, 'artifact'))
        p = OUT/('geometry-source-'+label+'.artifact.json')
        if check: assert p.read_bytes() == record.encoded(obj)
        else: record.write(p, obj)
        envelopes.append({'path': p.name, 'kind': 'artifact', 'sha256': record.sha(p)})
        for kind in ['hash', 'path', 'mutable-producer']:
            d = copy.deepcopy(obj)
            if kind == 'hash': d['payload_sha256'] = '0'*64
            elif kind == 'path': d['payload_path'] = '../escape.json'
            else: d['producer_version'] = 'main'
            found = errors(d, 'artifact'); assert found, (label, kind)
            checks.append({'envelope': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    for source, spec, raw in zip(sources, specs, raw_rows, strict=True):
        identity = source['id']; records = [r['record_id'] for r in source['geometry']['rows']]
        obj = {'schema_version': '0.1.0', 'dataset_id': 'AE-03:geometry-source:1.0.1:'+identity, 'project_id': 'AE-03',
            'source_url': spec['url'], 'source_version': 'Exact raw SHA256 '+raw['body']['sha256'], 'accessed_on': '2026-11-19',
            'evidence_class': 'derived', 'sensitivity': 'public_nonpersonal', 'row_count': len(records), 'parent_dataset_ids': [],
            'payload': {'artifact_id': ids['raw-'+identity], 'locator': 'successors/geometry-source-v1/'+raw['body']['path'], 'hash_scope': 'payload', 'sha256': raw['body']['sha256']},
            'rights': {'status': 'unresolved', 'basis': 'Public source access and attribution; explicit redistribution permission not established. Local analysis only.', 'allowed_uses': [], 'redistribution': 'requires_review'},
            'split_policy': {'grouping_key': 'Whole published geometry file and nominal propeller label; not independent specimen IDs',
                'time_policy': 'Radial coordinate is spatial,not experiment chronology; APC simulation date is retained,not assumed specimen age',
                'holdout_access_policy': 'All selected source tables were exposed before this descriptive local registration; no holdout or fitting split',
                'deduplication_policy': 'All original rows and source-line IDs retained; ordered stations required,no numerical row omission'},
            'splits': [{'name': 'source_all', 'record_ids': records}], 'limitations': limits}
        assert not errors(obj, 'dataset'), (identity, errors(obj, 'dataset'))
        p = OUT/('geometry-source-'+identity+'.dataset.json')
        if check: assert p.read_bytes() == record.encoded(obj)
        else: record.write(p, obj)
        envelopes.append({'path': p.name, 'kind': 'dataset', 'sha256': record.sha(p)})
        for kind in ['hash', 'path', 'row-count']:
            d = copy.deepcopy(obj)
            if kind == 'hash': d['payload']['sha256'] = '0'*64
            elif kind == 'path': d['payload']['locator'] = '../escape.json'
            else: d['row_count'] += 1
            found = errors(d, 'dataset'); assert found, (identity, kind)
            checks.append({'envelope': identity, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'envelopes': envelopes, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'source_row_locators': sum(len(s['geometry']['rows']) for s in sources), 'independent_physical_specimens_counted': False, 'FND_source_changed': False}
    if check: assert receipt.read_bytes() == record.encoded(result)
    else: record.write(receipt, result)
    print({'status': 'PASS', 'artifact_envelopes': len(payloads), 'dataset_manifests': len(sources), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'fnd']); p.add_argument('--check', action='store_true'); a = p.parse_args()
    globals()[a.mode](a.check)
