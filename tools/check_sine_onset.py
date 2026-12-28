"""Scientific corruptions and transitive sine-onset FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
from unittest.mock import patch

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/sine-onset-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_sine_onset import FREEZE, STUDY, AUDIT, UNITS


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'Sine_onset_certificate_refused', 'message': str(e)}]}
    raise AssertionError('forgery admitted: '+label)


def projection(row, original, trials, operator):
    assert row['accepted_particular_interval'] == original['relative_energy_error_interval']
    if original['status'] != 'CONDITIONAL_SOURCE_PATTERN_BOUND':
        assert row['status'] == original['status'] and row['rms_interval'] is None
    elif audit.F(original['forcing_squared_s_minus2']) == 0:
        assert row['status'] == 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED' and row['rms_interval'] is None
    else:
        last = trials[row['trial_ids'][-1]]['intersection_through_level']
        assert row['onset_component_interval'] == last
        nu2 = audit.F(original['forcing_squared_s_minus2'])
        ell = audit.F(operator['continuum_squared_frequency_interval_s_minus2'][0])
        onset = list(map(audit.F, last))
        assert row['rms_interval'] == record.pack(audit.rms_bounds(original['relative_energy_error_interval'], onset, nu2, ell))
        assert audit.F(row['all_time_error_over_static_amplitude_upper']) == audit.F(original['relative_energy_error_interval'][1])+onset[1]


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    d = record.load(STAGE/'results/study.json')
    checks = []
    for label, mutate in [
        ('wrong-status', lambda x: x.update(status='QUALIFIED')),
        ('wrong-version', lambda x: x.update(version='main')),
        ('physical-validation-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('damping-promotion', lambda x: x['limits'].update(damping_identified=True)),
        ('finite-time-RMS-promotion', lambda x: x['limits'].update(finite_time_RMS_or_convergence_rate=True)),
        ('rotor-spinup-promotion', lambda x: x['limits'].update(physical_rotor_spinup=True)),
        ('wrong-RMS-identity', lambda x: x.update(RMS_identity='particular solution alone')),
        ('source-domain-promotion', lambda x: x['views'][0].update(inherited_domain_status='validated_rotor')),
        ('missing-query', lambda x: x['queries'].pop()),
        ('missing-budget-role', lambda x: x['decisions'].pop()),
        ('missing-mass-state', lambda x: x['trials'].pop()),
        ('missing-form', lambda x: x['forms'].pop()),
        ('wrong-parent-pin', lambda x: x['parent_pins'].__setitem__(next(iter(record.PINS)), '0'*64)),
        ('changed-accepted-particular-bound', lambda x: x['queries'][0].update(accepted_particular_interval=['1', '1']))]:
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: audit.verify(fake, p)))
    masses = []
    for label, mutate in [
        ('mass-norm-hash-forgery', lambda x: x['trials'][0].update(mass_norm_squared_sha256='0'*64)),
        ('mass-norm-interval-forgery', lambda x: x['trials'][0].update(mass_norm_interval=['0', '0'])),
        ('onset-component-forgery', lambda x: x['trials'][0].update(onset_component_interval=['0', '0'])),
        ('old-state-identity-forgery', lambda x: x['trials'][0].update(parent_trial_id=999))]:
        fake = copy.deepcopy(d)
        mutate(fake)
        masses.append(refused(label, lambda: audit.verify(fake, p)))
    old, dyn, _ = record.parents()
    row = next(r for r in d['queries'] if r['rms_interval'] is not None)
    original = old['queries'][row['query_id']]
    operator = next(r for r in dyn['operators'] if r['operator_id'] == row['operator_id'])
    projection(row, original, d['trials'], operator)
    projections = []
    for label, mutate in [
        ('false-zero-RMS', lambda x: x.update(rms_interval=['0', '0'])),
        ('false-all-time-bound', lambda x: x.update(all_time_error_over_static_amplitude_upper='0')),
        ('worst-load-lower-as-source-lower', lambda x: x['rms_interval'].__setitem__(0, x['uniform_worst_RMS_reference'][0])),
        ('onset-component-discarded', lambda x: x.update(onset_component_interval=['0', '0'])),
        ('old-particular-bound-changed', lambda x: x.update(accepted_particular_interval=['0', '0']))]:
        fake = copy.deepcopy(row)
        mutate(fake)
        projections.append(refused(label, lambda: projection(fake, original, d['trials'], operator)))
    zero = next(r for r in d['queries'] if r['status'] == 'ZERO_SINE_FREQUENCY_RELATIVE_RMS_UNDEFINED')
    fake = copy.deepcopy(zero)
    fake.update(status='CONDITIONAL_SOURCE_SINE_RMS_BOUND', rms_interval=['0', '0'])
    projections.append(refused('zero-sine-as-budget-pass', lambda: projection(fake, old['queries'][zero['query_id']], d['trials'], operator)))
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'mass_certificate_refusals': len(masses),
        'RMS_projection_refusals': len(projections), 'checks': checks, 'mass_checks': masses, 'projection_checks': projections,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'pinned_positive_complete_audit': True, 'projection_refusals_are_not_repeated_complete_audits': True}
    path = OUT/'sine-onset-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'report_refusals': len(checks), 'mass_refusals': len(masses), 'projection_refusals': len(projections)})


def graph(cat):
    d = record.load(STAGE/'results/study.json')
    assert record.sha(STAGE/'results/study.json') == STUDY
    assert cat['version'] == 'ae03/sine-onset/lineage/1.0.0' and cat['study_sha256'] == STUDY and cat['unit_roles'] == UNITS
    assert cat['accepted_parent_reports'] == record.PINS
    assert cat['reconstructed_parent_trial_ids'] == [r['parent_trial_id'] for r in d['trials']]
    assert cat['new_mass_norm_hashes'] == [r['mass_norm_squared_sha256'] for r in d['trials']]
    for n, h in record.PINS.items():
        assert record.sha(OWNER/n) == h
    return {'accepted_parent_reports_reopened': 5, 'mass_certificate_links': 126,
        'old_and_new_identity_lists_complete': True, 'mass_numeric_reconstruction_repeated_by_graph': False}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'sine-onset-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    catalogue = record.load(OUT / 'sine-onset-lineage.json')
    reopened = graph(catalogue)
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'Sine_onset_dimensionless_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/sine-onset-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-21/sine-onset-analysis.json'),
        ('lineage', 'docs/results/2026/11-21/sine-onset-lineage.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:sine-onset:1.0.0:'+label, 'project_id': 'AE-03',
            'artifact_type': 'ConditionalSineOnsetRMSCertificate', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/sine-onset/'+label+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(UNITS), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': [
                'Authored sine force onset at fixed spin and zero incremental initial state in the inherited undamped beam. No physical rotor spinup,measured forcing,damping,finite-time RMS or stress/material-life validation.',
                'Relative long-time RMS includes the persistent homogeneous component. Exactly zero sine frequency is0/0undefined;old static particular identities stay accepted but cannot become RMSpasses.',
                'All26views/156queries/468roles and old source-domain exclusions remain. Missing NASApattern and zero aerodynamic denominators are unavailable. Worst-load lower bounds do not refute individual source patterns.',
                'Frozen separate polynomial and quadrature/reverse kernels are reused in place. New126mass norms reconstruct exact accepted old positive-frequency state hashes;old static/particular proofs are reused rather than globally regenerated. Shared IO,Fraction,source conversion and written theory;no formal proof checker.',
                'No empirical source,measurement,material life,native/consumer admission,hardware,operation,publication,installation or recovered-laptop merge. Fresh source export/install remain storage-gated. FNDvalidates structure/bytes,not physical truth.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('sine-onset-'+label+'.artifact.json')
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
                fake['units']['relative_RMS_energy_norm_error'] = 'm'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['missing-mass-certificate', 'forged-mass-hash', 'wrong-parent-identity']:
        fake = copy.deepcopy(catalogue)
        if kind == 'missing-mass-certificate':
            fake['new_mass_norm_hashes'].pop()
        elif kind == 'forged-mass-hash':
            fake['new_mass_norm_hashes'][0] = '0'*64
        else:
            fake['accepted_parent_reports'][next(iter(record.PINS))] = '0'*64
        graph_checks.append(refused(kind, lambda: graph(fake)))
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks, 'structured_tamper_refusals': len(checks),
        'transitive_source_graph': reopened, 'transitive_refusals': len(graph_checks), 'graph_checks': graph_checks,
        'FND_source_changed': False, 'physical_validation': False, 'new_measurements': 0}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'generic_refusals': len(checks), 'transitive_refusals': len(graph_checks)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    globals()[a.mode](a.check)
