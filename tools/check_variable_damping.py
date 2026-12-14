"""Full history-certificate reconstruction refusals and derived FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_variable_damping import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record


def emit(name, value, check):
    path = OUT/('variable-damping-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    accepted = domain.evaluate(original, FREEZE, STUDY, p)
    assert record.encoded(accepted) == (STAGE/'results/audit.json').read_bytes()
    i = next(i for i, f in enumerate(original['families']) if f['candidates'])
    j = next(i for i, t in enumerate(original['target_roles']) if t['horizon_s'] is not None)
    changes = [
        ('history-class-removed', lambda d: d.update(arbitrary_measurable_damping_histories=False)),
        ('time-dependent-Lyapunov', lambda d: d.update(common_time_independent_Lyapunov_form=False)),
        ('dwell-requirement-added', lambda d: d.update(damping_rate_or_dwell_bound_required=True)),
        ('fixed-spin-removed', lambda d: d.update(fixed_spin=False)),
        ('spinup-claim', lambda d: d.update(spinup_modelled=True)),
        ('forced-phasor-transfer', lambda d: d.update(old_forced_phasor_guarantees_transferred=True)),
        ('old-label-reclassification', lambda d: d.update(old_results_or_domains_reclassified=True)),
        ('family-omitted', lambda d: d['families'].pop()),
        ('physical-validation', lambda d: d.update(physical_validation=True)),
        ('view-omitted', lambda d: d['views'].pop()),
        ('target-omitted', lambda d: d['target_roles'].pop()),
        ('optimal-time-claim', lambda d: d.update(optimal_horizon_identified=True)),
        ('measurement', lambda d: d.update(new_measurements=1)),
        ('wrong-rate-units', lambda d: d['units'].update(energy_rate='s')),
        ('parent-identity', lambda d: d['parent_pins']['transient-energy-v1'].__setitem__('results/study.json', '0'*64)),
        ('source-family-identity', lambda d: d['families'][i].update(source_constant_family_sha256='0'*64)),
        ('damping-interval', lambda d: d['families'][i]['tau_interval_s'].__setitem__(0, '0')),
        ('spread-product', lambda d: d['families'][i].update(cross_form_product_upper_s='0')),
        ('relative-spread', lambda d: d['families'][i].update(relative_spread_to_actual_damping_upper='0')),
        ('reference-form', lambda d: d['families'][i].update(reference_damping_to_stiffness_upper_s='1000000')),
        ('epsilon', lambda d: d['families'][i]['candidates'][0].update(epsilon_s_minus1='0')),
        ('discriminant-root', lambda d: d['families'][i]['candidates'][0]['discriminant_root_interval_s_minus1'].__setitem__(1, '0')),
        ('dissipation-coefficient', lambda d: d['families'][i]['candidates'][0]['dissipation_coefficient_interval_s_minus1'].__setitem__(0, '1000000')),
        ('determinant', lambda d: d['families'][i]['candidates'][0].update(dissipation_matrix_determinant_lower_s_minus2='-1')),
        ('prefactor', lambda d: d['families'][i]['candidates'][0].update(energy_prefactor='0')),
        ('decay-rate', lambda d: d['families'][i]['candidates'][0].update(energy_rate_s_minus1='1000000')),
        ('binary-exponent', lambda d: d['families'][i]['candidates'][0]['targets'][0].update(integer_exponent=0)),
        ('selected-time', lambda d: d['target_roles'][j].update(horizon_s='0')),
        ('selected-candidate', lambda d: d['target_roles'][j].update(candidate_index=-1)),
        ('undamped-history-certified', lambda d: d['families'][0].update(status='UNIFORM_ARBITRARY_DAMPING_HISTORY_ENERGY_DECAY')),
        ('counts-forged', lambda d: d['counts'].update(energy_target_roles=0)),
        ('nested-integer-boolean', lambda d: d['families'][0].update(family_id=False))]
    assert len(changes) == 32
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert record.encoded(fake) != record.encoded(original)
        try:
            domain.evaluate(fake, FREEZE, STUDY, p)
        except ValueError as e:
            checks.append({'case': name, 'rejected': True, 'scope': 'complete_secondary_reconstruction_per_mutation',
                'structured_errors': [{'code': 'variable_damping_domain_rejection', 'message': str(e)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'complete_report_refusals': len(checks), 'checks': checks,
        'positive_complete_secondary_reconstruction_recomputed': True, 'complete_reconstruction_per_mutation': True,
        'pure_scalar_root_caches_may_be_reused': True, 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    transient, kelvin = record.parents()
    assert len(transient['families']) == 204
    path = OUT/'variable-damping-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent = record.load(OUT/'transient-energy-study.artifact.json')['artifact_id']
    refs = ['urn:sha256:'+pin for pins in record.PINS.values() for pin in pins.values()]
    refs += ['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'variable-damping-analysis.json'), ('lineage', OUT/'variable-damping-lineage.json'),
        ('families', OUT/'variable-damping-families.csv'), ('candidates', OUT/'variable-damping-candidates.csv'),
        ('views', OUT/'variable-damping-views.csv'), ('targets', OUT/'variable-damping-targets.csv'),
        ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for key, value in [('units', p['units']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived')]:
            if obj[key] != value:
                found.append({'code': 'variable_damping_'+key, 'path': key})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != [parent]:
            found.append({'code': 'variable_damping_source_graph', 'path': 'provenance'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:variable-damping:1.0.0:'+name, 'project_id': 'AE-03',
            'artifact_type': 'AuthoredArbitraryDampingHistoryEnergyEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/variable-damping/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs,
                'parent_artifact_ids': [parent]}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('variable-damping-'+name+'.artifact.json')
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
                fake['units']['energy_rate'] = 's'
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
        'source_binding_files_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'source_operator_families_rejoined': 204, 'source_ref_count': len(refs),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
