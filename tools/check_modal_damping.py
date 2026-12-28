"""Complete-report refusals and derived FND-01 integrity artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_modal_damping import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record
import source


def emit(name, value, check):
    path = OUT/('modal-damping-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    assert record.pack(domain.verify(original, FREEZE, STUDY)) == record.load(STAGE/'results/audit.json')
    index = next(i for i, r in enumerate(original['rows']) if r['separation'] == 'PROVEN_BELOW_FIRST_MODE' and
                 Q(r['forcing_squared_s_minus2']) > 0 and r['damping_card'] == 'rate_10_to_100')
    changes = [
        ('physical-damping-promotion', lambda d: d.update(physical_damping_identified=True)),
        ('source-load-error-promotion', lambda d: d.update(actual_source_load_error_identified=True)),
        ('transient-promotion', lambda d: d.update(initial_transient_certified=True)),
        ('source-domain-reclassification', lambda d: d.update(source_domains_reclassified=True)),
        ('native-admission', lambda d: d.update(native_or_consumer_admission=True)),
        ('physical-validation', lambda d: d.update(physical_validation=True)),
        ('new-measurement', lambda d: d.update(new_measurements=1)),
        ('wrong-rate-unit', lambda d: d['unit_roles'].update(damping_rate='Pa')),
        ('parent-identity-forged', lambda d: d['parent_pins'].__setitem__('results/study.json', '0'*64)),
        ('worst-upper-zeroed', lambda d: d['rows'][index]['worst_squared_error_interval'].__setitem__(1, '0')),
        ('best-lower-zeroed', lambda d: d['rows'][index]['best_squared_error_interval'].__setitem__(0, '0')),
        ('rate-interval-forged', lambda d: d['rows'][index]['alpha_interval_s_minus1'].__setitem__(1, '1000')),
        ('effect-sign-forged', lambda d: d['rows'][index].update(positive_rate_effect='invented')),
        ('source-force-forged', lambda d: d['rows'][index].update(forcing_squared_s_minus2='0')),
        ('row-omitted', lambda d: d['rows'].pop()),
        ('decision-forged', lambda d: d['decisions'][0].update(status='invented')),
        ('decision-omitted', lambda d: d['decisions'].pop()),
        ('parity-count-forged', lambda d: d['counts'].update(parent_undamped_decisions_reproduced=0)),
    ]
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            domain.verify(fake, FREEZE, STUDY)
        except ValueError as error:
            checks.append({'case': name, 'rejected': True, 'scope': 'complete_new_report',
                'structured_errors': [{'code': 'modal_damping_domain_rejection', 'message': str(error)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'positive_full_audit_recomputed': True, 'whole_report_refusals': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'whole_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    source.accepted()
    path = OUT/'modal-damping-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
             ('analysis', OUT/'modal-damping-analysis.json'), ('queries', OUT/'modal-damping-queries.csv'), ('decisions', OUT/'modal-damping-decisions.csv')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != p['unit_roles']:
            found.append({'code': 'modal_damping_units', 'path': 'units'})
        if obj['producer_version'] != 'sha256:'+FREEZE:
            found.append({'code': 'modal_damping_producer', 'path': 'producer_version'})
        return found
    artifacts, checks = [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:modal-damping:1.0.0:'+name, 'project_id': 'AE-03',
            'artifact_type': 'AuthoredMassDampingUniformErrorEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/modal-damping/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['unit_roles'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+source.PINS['results/study.json'], 'urn:sha256:'+record.sha(STAGE/'source-binding.json')],
                'parent_artifact_ids': []}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('modal-damping-'+name+'.artifact.json')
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
                fake['units']['damping_rate'] = 'Pa'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'FND_source_changed': False, 'new_dataset_issued': False, 'new_measurements': 0,
        'source_bindings_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']), 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['negative', 'contracts'])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    globals()[args.mode](args.check)
