"""Actual adaptive-domain refusals and transitive, unit-bound FND transport."""
import argparse
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
import io
from pathlib import Path
import sys

from analyze_graded_rotating import record, OWNER, STAGE, OUT, FREEZE
import audit as domain

AUDIT = 'ce2352374edf43d677cd5bf7ba119de53caca448ea1ccc69af9a539fd8b5874b'


def catalogue_errors(catalogue, report, protocol):
    errors = []
    bindings = catalogue['operators']
    links = [s['operator_id'] for c in report['chains'] for s in c['steps']]
    if (catalogue['version'] != record.VERSION or catalogue['freeze_sha256'] != FREEZE
            or catalogue['unit_roles'] != protocol['unit_roles']):
        errors.append({'code': 'graded_catalogue_roles_differ'})
    if [b['operator_id'] for b in bindings] != links or links != list(range(report['counts']['operator_pairs'])):
        errors.append({'code': 'graded_catalogue_link_closure_differs'})
    if len({b['path'] for b in bindings}) != len(bindings):
        errors.append({'code': 'graded_catalogue_duplicate_path'})
    for b in bindings:
        try:
            payload = record.read_operator(b)
            if payload['operator_id'] != b['operator_id'] or payload['unit_roles'] != protocol['unit_roles']:
                raise ValueError('operator identity/units differ')
        except ValueError as exc:
            errors.append({'code': 'graded_operator_payload_refused', 'reason': str(exc)})
    return errors


def baseline():
    protocol = record.checked(FREEZE)
    report = record.load(STAGE/'results/study.json')
    if record.sha(STAGE/'results/audit.json') != AUDIT:
        raise ValueError('external accepted audit pin differs')
    accepted = record.load(STAGE/'results/audit.json')
    if accepted['status'] != 'PASS' or accepted['study_sha256'] != record.sha(STAGE/'results/study.json'):
        raise ValueError('accepted baseline differs')
    catalogue = record.load(STAGE/'results/operators.json')
    if record.sha(STAGE/'results/operators.json') != report['operator_catalogue_sha256']:
        raise ValueError('catalogue report pin differs')
    errors = catalogue_errors(catalogue, report, protocol)
    if errors:
        raise ValueError(errors)
    return protocol, report, catalogue


def negative(check):
    _, base, catalogue = baseline()
    pin = record.sha(STAGE/'results/study.json')
    first = record.read_operator(catalogue['operators'][0])
    def premature(r, t):
        c = r['chains'][0]
        c['steps'].pop(); c.update(selected_mesh=128, stop_reason='WIDTH_TARGET_MET')
    mutations = [
        ('drop_chain', lambda r, t: r['chains'].pop()),
        ('skip_registered_level', lambda r, t: r['chains'][0]['steps'].pop(0)),
        ('wrong_chain_members', lambda r, t: r['chains'][0].update(members=['uniform'])),
        ('claim_physical_validation', lambda r, t: r.update(physical_validation=True)),
        ('hide_shared_numerical_API', lambda r, t: r.update(shared_inherited_numerical_APIs=False)),
        ('false_operator_units', lambda r, t: t['unit_roles'].update(tip_influence='m')),
        ('false_mass_grid', lambda r, t: t['lower_tension']['cells'][0].update(N='0')),
        ('false_operator_node', lambda r, t: t['lower_tension']['nodes'].__setitem__(1, ['999', '999'])),
        ('false_candidate_enclosure', lambda r, t: r['trials'][0].update(candidate_minimum_interval_m=['0', '0'])),
        ('false_recursive_intersection', lambda r, t: r['trials'][0].update(minimum_interval_m=['0', '0'])),
        ('false_width_label', lambda r, t: r['trials'][0].update(minimum_width_status='WITHIN_NUMERICAL_WIDTH_TARGET')),
        ('premature_stop', premature)]
    checks = []
    for name, mutate in mutations:
        changed, operator = deepcopy(base), deepcopy(first)
        mutate(changed, operator)
        try:
            with redirect_stdout(io.StringIO()):
                domain.audit(FREEZE, pin, supplied=changed, operator_overrides={0: operator})
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [
                {'code': 'graded_adaptive_domain_refused', 'reason': str(exc)}]})
        else:
            raise ValueError('forged adaptive report/operator accepted: '+name)
    result = {'status': 'PASS', 'positive_baseline': 'REOPENED_PINNED_ACCEPTED_FULL_AUDIT',
        'positive_baseline_recomputed_here': False, 'accepted_audit_sha256': AUDIT,
        'complete_report_or_operator_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': pin,
        'scope': 'Trusted original hashes/24 payloads reopened;12 in-memory domain mutations checked through actual auditor. Four full numerical replays recorded separately. No fresh positive numerical audit claimed by this control runner.'}
    path = OUT/'graded-rotating-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.exclusive(path, result)
    print({'status': 'PASS', 'domain_refusals': len(checks)})


def contracts(check):
    sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    protocol, report, catalogue = baseline()
    target = OUT/'graded-rotating-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = {'freeze': STAGE/'freeze.json', 'source-binding': STAGE/'source-binding.json',
        'study': STAGE/'results/study.json', 'audit': STAGE/'results/audit.json',
        'operators': STAGE/'results/operators.json', 'analysis': OUT/'graded-rotating-analysis.json',
        'final': OUT/'graded-rotating-final.csv'}
    units = {'length': 'm', 'deflection': 'm', 'force': 'N', 'external_aerodynamic_first_moment': 'N*m',
        'rigidity': 'N*m2', 'line_load': 'N/m', 'rotation': 'rpm', 'shape_ratio': '1',
        'unit_adjoint_slope': '1/N', 'unit_tip_influence': 'm/N'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'graded_units_differ'})
        if obj['payload_schema'] == 'ae03/graded-rotating/operators/1.0.0':
            found += catalogue_errors(catalogue, report, protocol)
        return found
    artifacts, checks = [], []
    for name, path in payloads.items():
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:graded-rotating:1.0.0:'+name,
            'project_id': 'AE-03', 'artifact_type': 'CertifiedConditionalGradedRotatingExtrema',
            'producer_version': 'sha256:'+FREEZE, 'payload_schema': 'ae03/graded-rotating/'+name+'/1.0.0',
            'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': record.sha(path),
            'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+record.sha(STAGE/'source-binding.json')], 'parent_artifact_ids': []},
            'limitations': [
                'Same8authored cases/40load classes/120final views,including6infeasible views and3outside-domain source cases. No new specimen or holdout.',
                'Post-parent-outcome adaptive graded refinement:180trial rows,24paired operators/48stepBVPs,all228available endpoint widths within1percent. Parent151unresolved outcome preserved.',
                'Enclosures concern the fixed-geometry static model and original external aerodynamic first moment,not elastic root reaction or physical uncertainty.',
                'Primary and audit share hash-pinned inherited directed arithmetic and analytic/numerical APIs;source/grid/adaptive controllers and elimination directions differ. No formal proof checker or independent arithmetic library.',
                'Catalogue is transitively checked against all24compressed/canonical payloads and report links;FND generic payload hashing alone does not establish this graph.',
                '63ratio increases,12decreases,36equalities,3unresolved orders,6refusals;all12decreases outside declared domain. Absolute response and shape ratio have different order properties.',
                'No material calibration,dynamics,aerodynamic feedback,extension-dependent tension,qualified strength/fatigue,physical rotor/aircraft,native/consumer,hardware,publication or operating authority.',
                'No measured dataset issued. Older failures/uncertainty preserved;source export/fresh installation storage-gated;recovered laptop data not inspected or merged.']}
        found = errors(obj)
        if found:
            raise ValueError(found)
        artifact = OUT/('graded-rotating-'+name+'.artifact.json')
        if check:
            assert artifact.read_bytes() == record.encoded(obj)
        else:
            record.exclusive(artifact, obj)
        artifacts.append({'path': artifact.name, 'sha256': record.sha(artifact)})
        for kind in ['payload', 'producer', 'units']:
            fake = deepcopy(obj)
            if kind == 'payload': fake['payload_sha256'] = '0'*64
            elif kind == 'producer': fake['producer_version'] = 'main'
            else: fake['units']['deflection'] = 'W'
            found = errors(fake)
            if not found:
                raise ValueError('FND tamper accepted')
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    for kind in ['drop_binding', 'duplicate_path', 'canonical_hash']:
        fake = deepcopy(catalogue)
        if kind == 'drop_binding': fake['operators'].pop()
        elif kind == 'duplicate_path': fake['operators'][1]['path'] = fake['operators'][0]['path']
        else: fake['operators'][0]['canonical_sha256'] = '0'*64
        found = catalogue_errors(fake, report, protocol)
        if not found:
            raise ValueError('transitive catalogue tamper accepted')
        checks.append({'artifact': 'operators', 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts,
        'structured_tamper_refusals': len(checks), 'generic_FND_refusals': 21,
        'transitive_graph_refusals': 3, 'transitively_verified_operators': len(catalogue['operators']),
        'checks': checks, 'new_dataset_issued': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.exclusive(target, result)
    print({'status': 'PASS', 'FND_artifacts': len(artifacts), 'tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true'); args = p.parse_args()
    globals()[args.mode](args.check)
