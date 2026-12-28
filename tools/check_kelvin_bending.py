"""Actual complete-audit refusals and producer-bound derived FND records."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_kelvin_bending import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record
import source


def emit(name, value, check):
    target = OUT/('kelvin-bending-'+name+'.json')
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)


def negative(check=False):
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    assert record.pack(domain.verify(original, FREEZE, STUDY)) == record.load(STAGE/'results/audit.json')
    i = next(i for i, r in enumerate(original['rows']) if r['perturbation_norm_squared_upper'] is not None and Q(r['perturbation_norm_squared_upper']) > 0)
    j = next(i for i, r in enumerate(original['rows']) if r['material_card'] == 'no_material_viscosity' and
             r['worst_squared_error_interval'] is not None and Q(r['worst_squared_error_interval'][1]) > 0)
    changes = [
        ('material-calibration', lambda d: d.update(physical_material_damping_identified=True)),
        ('actual-load-error', lambda d: d.update(actual_source_load_error_identified=True)),
        ('transient', lambda d: d.update(initial_transient_certified=True)),
        ('source-domain', lambda d: d.update(source_domains_reclassified=True)),
        ('sharp-spinning-norm', lambda d: d.update(sharp_spinning_material_norm_identified=True)),
        ('native-admission', lambda d: d.update(native_or_consumer_admission=True)),
        ('physical-validation', lambda d: d.update(physical_validation=True)),
        ('measurement', lambda d: d.update(new_measurements=1)),
        ('authority', lambda d: d.update(operating_authority='hardware')),
        ('wrong-time-unit', lambda d: d['unit_roles'].update(bending_viscosity_time='Pa')),
        ('parent-identity', lambda d: d['parent_pins']['modal-damping-v1'].__setitem__('results/study.json', '0'*64)),
        ('centrifugal-trace', lambda d: d['operators'][0].update(centrifugal_trace_s2='0')),
        ('centrifugal-form-bound', lambda d: d['operators'][1].update(relative_centrifugal_form_upper='0')),
        ('worst-upper-zeroed', lambda d: d['rows'][i]['worst_squared_error_interval'].__setitem__(1, '0')),
        ('best-lower-excess', lambda d: d['rows'][i]['best_squared_error_interval'].__setitem__(0, '99999999999999')),
        ('defect-removed', lambda d: d['rows'][i].update(perturbation_norm_squared_upper='0')),
        ('reference-forged', lambda d: d['rows'][i]['rayleigh_worst_squared_error_interval'].__setitem__(1, '0')),
        ('floor-removed', lambda d: d['rows'][i]['high_mode_floor_squared_interval'].__setitem__(1, '0')),
        ('viscosity-interval', lambda d: d['rows'][i]['tau_interval_s'].__setitem__(1, '1000')),
        ('forcing', lambda d: d['rows'][i].update(forcing_squared_s_minus2='0')),
        ('separation', lambda d: d['rows'][i].update(separation='invented')),
        ('row-omitted', lambda d: d['rows'].pop()),
        ('decision-forged', lambda d: d['decisions'][0].update(status='invented')),
        ('decision-omitted', lambda d: d['decisions'].pop()),
        ('parity-count', lambda d: d['counts'].update(exact_parent_mass_decision_parities=0)),
        ('mass-only-parity', lambda d: d['rows'][j]['worst_squared_error_interval'].__setitem__(1, str(Q(d['rows'][j]['worst_squared_error_interval'][1])+1))),
        ('unknown-field', lambda d: d.update(invented=True))]
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            domain.verify(fake, FREEZE, STUDY)
        except ValueError as e:
            checks.append({'case': name, 'rejected': True, 'scope': 'actual_complete_domain_audit',
                'structured_errors': [{'code': 'kelvin_bending_domain_rejection', 'message': str(e)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'positive_complete_audit_recomputed': True, 'whole_record_refusals': len(checks),
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'whole_record_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    source.accepted()
    target = OUT/'kelvin-bending-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent = record.load(OWNER/'docs/results/2026/11-21/modal-damping-study.artifact.json')['artifact_id']
    refs = ['urn:sha256:'+source.PINS[stage]['results/study.json'] for stage in source.PINS]
    refs += ['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'kelvin-bending-analysis.json'), ('operators', OUT/'kelvin-bending-operators.csv'),
        ('queries', OUT/'kelvin-bending-queries.csv'), ('decisions', OUT/'kelvin-bending-decisions.csv'), ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for field, value in [('units', p['unit_roles']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived')]:
            if obj[field] != value:
                found.append({'code': 'kelvin_bending_'+field, 'path': field})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != [parent]:
            found.append({'code': 'kelvin_bending_source_graph', 'path': 'provenance'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:kelvin-bending:1.0.0:'+name, 'project_id': 'AE-03',
            'artifact_type': 'AuthoredKelvinBendingContinuumEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/kelvin-bending/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['unit_roles'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs, 'parent_artifact_ids': [parent]},
            'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        path = OUT/('kelvin-bending-'+name+'.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['bending_viscosity_time'] = 'Pa'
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
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'source_graph_refusals': graph, 'source_bindings_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['negative', 'contracts'])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    globals()[args.mode](args.check)
