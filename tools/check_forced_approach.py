"""Actual complete-audit corruptions and producer-bound derived FND records."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_forced_approach import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record


def emit(name, value, check):
    path = OUT/('forced-approach-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    assert record.pack(domain.evaluate(original, FREEZE, STUDY, p)) == record.load(STAGE/'results/audit.json')
    i = next(j for j, x in enumerate(original['jobs']) if Q(x['forcing_squared_s_minus2']) > 0 and x['phasor_gain_squared_upper'] is not None)
    j = next(j for j, x in enumerate(original['targets']) if x['quasistatic']['status'] == 'SUFFICIENT_ALL_FUTURE_BOUND')
    changes = [(n, lambda d, n=n: d.update({n: True})) for n in ['physical_validation', 'physical_settling_identified',
        'optimal_times_identified', 'actual_aerodynamic_load_error_identified', 'native_or_consumer_admission',
        'source_domains_reclassified', 'old_sine_RMS_rewritten']]
    changes += [(n, lambda d, n=n: d.update({n: False})) for n in ['arbitrary_common_forcing_phase', 'incremental_initial_rest', 'static_amplitude_normalization']]
    changes += [
        ('measurement', lambda d: d.update(new_measurements=1)),
        ('authority', lambda d: d.update(operating_authority='hardware')),
        ('units', lambda d: d['units'].update(horizon='Hz')),
        ('parent', lambda d: d['parent_pins']['transient-energy-v1'].__setitem__('results/study.json', '0'*64)),
        ('source-rows', lambda d: d.update(source_rows_sha256='0'*64)),
        ('source-decisions', lambda d: d.update(source_decisions_sha256='0'*64)),
        ('energy-family-source', lambda d: d.update(source_energy_families_sha256='0'*64))]
    for n in ['mass_stiffness_ratio_witness_s2', 'form_modulus_squared_lower', 'phasor_gain_squared_upper',
              'twice_initial_energy_ratio_upper', 'steady_norm_upper', 'forcing_squared_s_minus2']:
        changes.append(('numeric-'+n, lambda d, n=n: d['jobs'][i].__setitem__(n, '999999999')))
    changes += [
        ('family-join', lambda d: d['jobs'][i].update(family_id=-1)),
        ('numeric-job-omitted', lambda d: d['jobs'].pop()),
        ('steady-margin', lambda d: d['targets'][j].update(quasistatic_margin='0')),
        ('periodic-time', lambda d: d['targets'][j]['periodic']['integer_exponents'].__setitem__(0, 0)),
        ('quasistatic-time', lambda d: d['targets'][j]['quasistatic']['integer_exponents'].__setitem__(0, 0)),
        ('selected-candidate', lambda d: d['targets'][j]['quasistatic'].update(candidate_index=99)),
        ('source-view', lambda d: d['views'][0].update(source_row_sha256='0'*64)),
        ('old-status', lambda d: d['roles'][0].update(parent_status='invented')),
        ('unknown-field', lambda d: d.update(invented=True))]
    assert len(changes) == 32
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            domain.evaluate(fake, FREEZE, STUDY, p)
        except ValueError as error:
            checks.append({'case': name, 'rejected': True, 'scope': 'actual_complete_scientific_reconstruction',
                'structured_errors': [{'code': 'forced_approach_domain_rejection', 'message': str(error)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'positive_complete_audit_recomputed': True, 'complete_reconstruction_per_mutation': True,
        'complete_report_refusals': len(checks), 'checks': checks, 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print(record.encoded({'status': 'PASS', 'complete_report_refusals': len(checks)}).decode(), end='')


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    record.parents()
    path = OUT/'forced-approach-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parents = [record.load(OUT/(name+'-study.artifact.json'))['artifact_id'] for name in ['transient-energy', 'kelvin-bending']]
    refs = ['urn:sha256:'+v for pins in record.PINS.values() for v in pins.values()]+['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'forced-approach-analysis.json'), ('jobs', OUT/'forced-approach-jobs.csv'),
        ('targets', OUT/'forced-approach-targets.csv'), ('views', OUT/'forced-approach-views.csv'),
        ('roles', OUT/'forced-approach-roles.csv'), ('lineage', OUT/'forced-approach-lineage.json'), ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for n, value in [('units', p['units']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived'), ('limitations', p['limits'])]:
            if obj[n] != value:
                found.append({'code': 'forced_approach_'+n, 'path': n})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != parents:
            found.append({'code': 'forced_approach_source_graph', 'path': 'provenance'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:forced-approach:1.0.0:'+name, 'project_id': 'AE-03',
            'artifact_type': 'AuthoredRestOnsetBeamApproachEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/forced-approach/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs, 'parent_artifact_ids': parents},
            'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('forced-approach-'+name+'.artifact.json')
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
                fake['units']['horizon'] = 'Hz'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
        if name == 'study':
            for kind in ['source', 'parent', 'evidence-class']:
                fake = copy.deepcopy(obj)
                if kind == 'source':
                    fake['provenance']['source_refs'][0] = 'urn:sha256:'+'0'*64
                elif kind == 'parent':
                    fake['provenance']['parent_artifact_ids'] = []
                else:
                    fake['evidence_class'] = 'empirical'
                found = errors(fake)
                assert found
                graph.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
        'structured_tamper_refusals': len(checks), 'source_graph_refusals': graph, 'parent_payloads_reopened': 12,
        'source_reference_bindings': 13, 'source_binding_files_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
