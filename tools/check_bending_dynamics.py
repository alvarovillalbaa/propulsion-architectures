"""Complete-report corruptions and typed source/domain interchange checks."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
from analyze_bending_dynamics import accepted, source_graph, record, audit, OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT


def negative(check):
    _, baseline, _ = accepted()
    def wrong_matrix(r):
        r['cards'][0]['mass_matrix'][0][0] = '0'
    def false_ritz_lower(r):
        r['operators'][0]['continuum_squared_frequency_interval_s_minus2'][0] = r['operators'][0]['ritz_trials'][-1]['ritz_squared_frequency_bracket_s_minus2'][0]
    def invent_success(r):
        next(d for d in r['decisions'] if d['status'] == 'UNIFORM_ERROR_BUDGET_UNRESOLVED')['status'] = 'UNIFORM_ERROR_BUDGET_CERTIFIED'
    mutations = [
        ('drop_source_view', lambda r: r['views'].pop()),
        ('erase_old_domain_exclusion', lambda r: next(v for v in r['views'] if v['inherited_domain_status'] == 'outside_declared_1D_domain').update(inherited_domain_status='computed_within_declared_1D_domain')),
        ('wrong_mass_matrix', wrong_matrix),
        ('false_compliance_trace', lambda r: r['cards'][0].update(compliance_trace_s2='1')),
        ('Ritz_lower_as_continuum_lower', false_ritz_lower),
        ('wrong_angular_speed', lambda r: r['operators'][1].update(Omega_squared_s_minus2='0')),
        ('drop_Ritz_space', lambda r: r['operators'][0]['ritz_trials'].pop()),
        ('false_frequency_display', lambda r: r['operators'][0].update(frequency_Hz_interval=['0', '0'])),
        ('admit_unresolved_budget', invent_success),
        ('turn_source_disjoint_into_overlap', lambda r: next(c for c in r['source_comparisons'] if c['printing_box_status'].startswith('DISJOINT')).update(printing_box_status='OVERLAPS_MODEL_ENCLOSURE')),
        ('claim_actual_load_error', lambda r: r.update(actual_spatial_load_error_identified=True)),
        ('claim_physical_validation', lambda r: r.update(physical_validation=True))]
    checks = []
    for name, mutate in mutations:
        fake = deepcopy(baseline)
        mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'bending_dynamics_domain_refused', 'reason': str(exc)}]})
        else:
            raise ValueError('forged complete report accepted:' + name)
    result = {'status': 'PASS', 'positive_baseline_recomputed': True, 'complete_report_refusals': 12, 'exceptions_counted': ['ValueError'],
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT, 'on_disk_sources_changed': False}
    path = OUT / 'bending-dynamics-negative.json'
    if check:
        if path.read_bytes() != record.encoded(result):
            raise ValueError('negative readback differs')
    else:
        record.exclusive(path, result)
    print({'status': 'PASS', 'complete_report_refusals': 12, 'corruptions_reexecuted': True})


def contracts(check):
    sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    p, report, _ = accepted()
    target = OUT / 'bending-dynamics-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = {'freeze': STAGE / 'freeze.json', 'source-binding': STAGE / 'source-binding.json', 'source-table': STAGE / 'source-table.json',
        'study': STAGE / 'results/study.json', 'audit': STAGE / 'results/audit.json', 'analysis': OUT / 'bending-dynamics-analysis.json',
        'operators': OUT / 'bending-dynamics-operators.csv', 'decisions': OUT / 'bending-dynamics-decisions.csv'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != p['unit_roles']:
            found.append({'code': 'bending_dynamics_units_differ'})
        if obj['payload_schema'] == 'ae03/bending-dynamics/study/1.0.0':
            found += source_graph(report, p)
        return found
    artifacts, checks = [], []
    for role, path in payloads.items():
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:bending-dynamics:1.0.0:' + role, 'project_id': 'AE-03',
            'artifact_type': 'ConditionalFlapFrequencyAndHarmonicError', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'ae03/bending-dynamics/' + role + '/1.0.0', 'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': record.sha(path),
            'units': dict(p['unit_roles']), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + record.sha(STAGE / 'source-binding.json'), 'https://ntrs.nasa.gov/citations/19930005610'], 'parent_artifact_ids': []},
            'limitations': [
                'Same8exposed authored source roles/5cards at0/1500/3000rpm,plus a separately conditional printed NASA numerical benchmark. All old source-domain exclusions remain;shared operators do not make repeated load roles new frequency observations.',
                'Only distributed transverse kinetic energy is added to fixed geometry and unextended centrifugal tension. This uncoupled linear flap model omits in-plane/Coriolis,gyroscopic,shear/rotary inertia,aerodynamic feedback,damping and start-up dynamics.',
                'The continuum lower bound uses compliance trace plus centrifugal coercivity. The dimension2/4/6Ritzfirst-root upper bounds are continuum upper bounds;finite Ritzlower endpoints are not continuum lower bounds. No exact eigenvalue is claimed.',
                'Harmonic error is a sharp worst-spatial-load operator norm in stiffness energy below the first mode. Refuting a uniform budget does not identify the error of an old aerodynamic load shape or a stress/fatigue tolerance. Separation outside the certified regime remains unavailable.',
                'NASA-CR-189212Table4is a published numerical comparison,not an experiment. Exact printed input tokens and authored zero offset do not reconstruct hidden inputs. Source modes2/3are retained but not newly solved;0.005Hzboxes are printing sensitivities,not metrology.',
                'Official metadata and PDF text were read. Binary body hashing,source visualization and independent transcription/rights review remain pending after screenshot cache failure. Input inertia was not replaced by its geometric value or fitted to output.',
                'Primary/audit share source conversion,Fraction,serialization and written model. Exact interpolatory quadrature and reverse elimination are separate algorithms,not an independent arithmetic library or formal proof checker.',
                'No new measurements,independent holdout,physical material/rotor/fatigue qualification,native/consumer or aircraft admission,hardware,publication or operating authority. Old protocols,negative outcomes and failures remain unchanged;source export/fresh install stay storage-gated.']}
        found = errors(obj)
        if found:
            raise ValueError(found)
        artifact_path = OUT / ('bending-dynamics-' + role + '.artifact.json')
        if check:
            if artifact_path.read_bytes() != record.encoded(obj):
                raise ValueError('FND artifact differs')
        else:
            record.exclusive(artifact_path, obj)
        artifacts.append({'path': artifact_path.name, 'sha256': record.sha(artifact_path)})
        for kind in ['payload', 'producer', 'units']:
            fake = deepcopy(obj)
            if kind == 'payload':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['frequency'] = 'rpm'
            found = errors(fake)
            if not found:
                raise ValueError('FND forgery accepted')
            checks.append({'artifact': role, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    transitive = []
    for kind in ['parent_identity', 'drop_view', 'wrong_operator_link']:
        fake = deepcopy(report)
        if kind == 'parent_identity':
            fake['parent_report_sha256']['spin-load-order-v1'] = '0' * 64
        elif kind == 'drop_view':
            fake['views'].pop()
        else:
            fake['views'][0]['operator_id'] = 999
        found = source_graph(fake, p)
        if not found:
            raise ValueError('source/domain graph forgery accepted')
        transitive.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'generic_tamper_refusals': 24, 'source_graph_refusals': 3,
        'checks': checks, 'transitive_checks': transitive, 'new_observation_dataset_issued': False, 'FND_source_changed': False, 'physical_validation': False}
    if check:
        if target.read_bytes() != record.encoded(result):
            raise ValueError('FND replay differs')
    else:
        record.exclusive(target, result)
    print({'status': 'PASS', 'FND_artifacts': 8, 'generic_refusals': 24, 'source_graph_refusals': 3})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
