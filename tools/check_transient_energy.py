"""Complete mathematical-report refusals and producer-bound FND evidence."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_transient_energy import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record


def emit(name, value, check):
    path = OUT/('transient-energy-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    assert record.pack(domain.evaluate(original, FREEZE, STUDY, p)) == record.load(STAGE/'results/audit.json')
    i = next(j for j, f in enumerate(original['families']) if f['candidates'])
    j = next(j for j, t in enumerate(original['target_roles']) if t['horizon_s'] is not None)
    changes = [(name, lambda d, name=name: d.update({name: True})) for name in [
        'physical_validation', 'material_damping_identified', 'actual_initial_energy_identified',
        'actual_forced_settling_time_identified', 'optimal_horizon_identified', 'native_or_consumer_admission']]
    changes += [
        ('measurement', lambda d: d.update(new_measurements=1)),
        ('authority', lambda d: d.update(operating_authority='hardware')),
        ('units', lambda d: d['units'].update(horizon='Hz')),
        ('parent', lambda d: d['parent_pins']['kelvin-bending-v1'].__setitem__('results/study.json', '0'*64)),
        ('source-views', lambda d: d.update(source_views_sha256='0'*64)),
        ('source-rows', lambda d: d.update(source_kelvin_rows_sha256='0'*64)),
        ('source-decisions', lambda d: d.update(source_kelvin_decisions_sha256='0'*64)),
        ('spectral-lower', lambda d: d['operators'][0].update(L_s_minus2='1')),
        ('zero-spin-lower', lambda d: d['operators'][0].update(L0_s_minus2='1')),
        ('centrifugal-form', lambda d: d['operators'][1].update(relative_centrifugal_form_upper='0')),
        ('root', lambda d: d['families'][i]['spectral_root_interval_s_minus1'].__setitem__(0, '0')),
        ('pure-bending-lower', lambda d: d['families'][i].update(pure_bending_mass_lower_s_minus2='0')),
        ('velocity-damping-lower', lambda d: d['families'][i].update(velocity_damping_lower_s_minus1='0')),
        ('damping-stiffness-upper', lambda d: d['families'][i].update(damping_to_stiffness_upper_s='0'))]
    for field in ['epsilon_s_minus1', 'lyapunov_lower', 'lyapunov_upper', 'energy_prefactor', 'energy_rate_s_minus1',
                  'dissipation_margin_s_minus1', 'prefactor_binary_ceiling_power']:
        changes.append(('candidate-'+field, lambda d, field=field: d['families'][i]['candidates'][0].__setitem__(field, '999999')))
    changes += [
        ('candidate-horizon', lambda d: d['families'][i]['candidates'][0]['targets'][0].update(horizon_s='0')),
        ('view-omitted', lambda d: d['views'].pop()),
        ('view-horizon', lambda d: d['target_roles'][j].update(horizon_s='0')),
        ('undamped-conservation', lambda d: d['target_roles'][0].update(status='UNIFORM_ALL_FUTURE_ENERGY_CONTRACTION')),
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
                'structured_errors': [{'code': 'transient_energy_domain_rejection', 'message': str(error)}]})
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
    target = OUT/'transient-energy-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent = record.load(OUT/'kelvin-bending-study.artifact.json')['artifact_id']
    refs = ['urn:sha256:'+pin for pins in record.PINS.values() for pin in pins.values()]
    refs.append('urn:sha256:'+record.sha(STAGE/'source-binding.json'))
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'transient-energy-analysis.json'), ('operators', OUT/'transient-energy-operators.csv'),
        ('families', OUT/'transient-energy-families.csv'), ('candidates', OUT/'transient-energy-candidates.csv'),
        ('targets', OUT/'transient-energy-targets.csv'), ('lineage', OUT/'transient-energy-lineage.json'), ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for field, value in [('units', p['units']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived')]:
            if obj[field] != value:
                found.append({'code': 'transient_energy_'+field, 'path': field})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != [parent]:
            found.append({'code': 'transient_energy_source_graph', 'path': 'provenance'})
        if obj['limitations'] != p['limits']:
            found.append({'code': 'transient_energy_limits', 'path': 'limitations'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:transient-energy:1.0.0:'+name, 'project_id': 'AE-03',
            'artifact_type': 'AuthoredHomogeneousBeamEnergyEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/transient-energy/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs, 'parent_artifact_ids': [parent]},
            'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        path = OUT/('transient-energy-'+name+'.artifact.json')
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
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'source_graph_refusals': graph, 'parent_payloads_reopened': 8,
        'source_reference_bindings': 9, 'source_binding_files_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
