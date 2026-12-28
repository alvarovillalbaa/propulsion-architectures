"""Independent full-report corruptions and portable derived evidence."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
import analyze_load_harmonic as presentation
record = presentation.record
OWNER, STAGE, OUT = presentation.OWNER, presentation.STAGE, presentation.OUT
FREEZE, STUDY, AUDIT = presentation.FREEZE, presentation.STUDY, presentation.AUDIT


def negative(check=False):
    path = OUT / 'load-harmonic-negative.json'
    if check:
        d = record.load(path)
        assert d['status'] == 'PASS' and d['checker_sha256'] == record.sha(Path(__file__)) and d['study_sha256'] == STUDY
        assert len(d['checks']) == d['complete_report_corruptions_refused'] == 8 and all(c['rejected'] for c in d['checks'])
        assert path.read_bytes() == record.encoded(d)
        print({'status': 'PASS', 'negative_receipt_readback': 8, 'corruptions_reexecuted': False})
        return
    import audit
    original = record.load(STAGE / 'results/study.json')
    audit.verify(original, FREEZE)
    zero = next(i for i, q in enumerate(original['queries']) if q['status'] == 'ZERO_AERODYNAMIC_LOAD_RELATIVE_UNDEFINED')
    missing = next(i for i, q in enumerate(original['queries']) if q['status'] == 'SOURCE_SPATIAL_LOAD_NOT_SUPPLIED')
    outside = next(i for i, q in enumerate(original['queries']) if q['source_domain_status'] == 'outside_declared_1D_domain')
    changes = [('missing-query', lambda d: d['queries'].pop()),
        ('zero-over-zero-budget-promotion', lambda d: d['queries'][zero].update(status='CONDITIONAL_SOURCE_PATTERN_BOUND', relative_energy_error_interval=['0', '0'])),
        ('invented-NASA-pattern', lambda d: d['queries'][missing].update(status='CONDITIONAL_SOURCE_PATTERN_BOUND', relative_energy_error_interval=['0', '0'])),
        ('understated-source-error', lambda d: d['queries'][1].update(relative_energy_error_interval=['0', '0'])),
        ('rewritten-form-matrix', lambda d: d['static_trials'][0].update(form_sha256='0' * 64)),
        ('false-coercivity', lambda d: d['trials'][1].update(coercivity_fraction='1/2')),
        ('outside-domain-promoted', lambda d: d['queries'][outside].update(source_domain_status='computed_within_declared_1D_domain')),
        ('physical-validation-promoted', lambda d: d.update(physical_validation=True))]
    # Select a genuinely nonzero source-error tuple,including when the first
    # source speed is zero and several registered forcing orders coincide.
    nonzero = next(i for i, q in enumerate(original['queries']) if q['relative_energy_error_interval'] and q['relative_energy_error_interval'] != ['0', '0'])
    changes[3] = ('understated-source-error', lambda d: d['queries'][nonzero].update(relative_energy_error_interval=['0', '0']))
    checks = []
    for label, change in changes:
        fake = copy.deepcopy(original)
        change(fake)
        assert fake != original
        try:
            audit.verify(fake, FREEZE)
        except ValueError as e:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'independent_complete_report_mismatch', 'message': str(e)}]})
        else:
            raise ValueError('corruption admitted:' + label)
    result = {'status': 'PASS', 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'positive_baseline_recomputed': True, 'fixed_independent_expected_report_cached_within_process': True,
        'primary_numerical_kernel_imported': False, 'source_or_outcome_files_mutated': False}
    record.write(path, result)
    print({'status': 'PASS', 'whole_report_refusals': len(checks)})


def contracts(check=False):
    sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    path = OUT / 'load-harmonic-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/load-harmonic-v1/'
    parent = record.load(OUT / 'bending-dynamics-study.artifact.json')['artifact_id']
    units = dict(p['unit_roles'], energy_norm='sqrt(J)', residual_dual_bound='sqrt(J)')
    entries = [('freeze', prefix + 'freeze.json'), ('source-binding', prefix + 'source-binding.json'),
        ('protocol', prefix + 'protocol.json'), ('study', prefix + 'results/study.json'), ('audit', prefix + 'results/audit.json'),
        ('analysis', 'docs/results/2026/11-20/load-harmonic-analysis.json'), ('queries', 'docs/results/2026/11-20/load-harmonic-queries.csv'),
        ('trials', 'docs/results/2026/11-20/load-harmonic-trials.csv'), ('decisions', 'docs/results/2026/11-20/load-harmonic-decisions.csv')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'load_harmonic_unit_contract', 'path': 'units'})
        return found
    artifacts, checks = [], []
    for label, payload in entries:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:load-harmonic:1.0.0:' + label, 'project_id': 'AE-03',
            'artifact_type': 'ConditionalHarmonicPatternEvidence', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'ae03/load-harmonic/' + label + '/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER / payload),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': [prefix + 'derivation.md', 'successors/bending-dynamics-v1/derivation.md', 'https://arxiv.org/abs/1705.07607'],
                'parent_artifact_ids': [parent]}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT / ('load-harmonic-' + label + '.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['payload-hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'payload-hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['energy_form'] = 'W'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'scope': 'Generic schema,payload bytes,producer and declared units;not transitive scientific validation or consumer admission.',
        'FND_source_changed': False, 'new_dataset_issued': False, 'physical_validation': False}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'derived_artifacts': len(artifacts), 'generic_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    globals()[args.mode](args.check)
