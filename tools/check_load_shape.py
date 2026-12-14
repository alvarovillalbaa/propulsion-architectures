"""Complete-report domain mutations and unit-bound derived FND artifacts."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

from analyze_load_shape import record, STAGE, OUT, OWNER, FREEZE
import audit as domain


def negative(check):
    report = record.load(STAGE/'results/study.json')
    pin = record.sha(STAGE/'results/study.json')
    domain.audit(FREEZE, pin)
    def finite(r):
        return next(s for s in r['slots'] if s['status'] == 'ATTAINED_DISTINCT_EXTREMA')
    mutations = [
        ('drop_slot', lambda r: r['slots'].pop()),
        ('drop_source', lambda r: r['sources'].pop()),
        ('wrong_fixed_force', lambda r: r['sources'][0].update(aerodynamic_force_N='1')),
        ('wrong_cubic_influence', lambda r: r['sources'][0]['kernel'][0]['coefficients'].__setitem__(2, '0')),
        ('wrong_lower_bound', lambda r: finite(r).update(lower_m='0')),
        ('wrong_extremal_support', lambda r: finite(r)['lower_load'][0].update(a='0')),
        ('wrong_cap_applicability', lambda r: finite(r).update(source_load_within_cap=False)),
        ('claim_limit_attained', lambda r: next(s for s in r['slots'] if s['status'] == 'SHARP_UNATTAINED_DENSITY_LIMITS').update(status='ATTAINED_UNIQUE_LOAD')),
        ('erase_parent_exclusion', lambda r: next(s for s in r['slots'] if s['case'] == 'thin_outer_half').update(inherited_domain_status='computed_within_declared_1D_domain')),
        ('wrong_convergence_bound', lambda r: r['finite_density_limit_approaches'][0].update(lower_error_bound_m='0')),
        ('claim_measurement', lambda r: r.update(new_measurements=1)),
        ('claim_physical_bound', lambda r: r.update(physical_deflection_bounds=True)),
    ]
    checks = []
    for name, mutate in mutations:
        changed = deepcopy(report)
        mutate(changed)
        try:
            domain.audit(FREEZE, pin, supplied_report=changed)
        except (ValueError, StopIteration) as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'load_shape_domain_refused', 'reason': str(exc)}]})
        else:
            raise ValueError('corruption admitted:' + name)
    result = {'status': 'PASS', 'positive_baseline_verified': True, 'complete_report_corruptions_refused': len(checks),
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': pin,
        'scope': 'Mutated in-memory whole reports are checked after trusted original file pins;tests domain refusal separately from raw-byte integrity.'}
    path = OUT/'load-shape-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.exclusive(path, result)
    print({'status': 'PASS', 'domain_report_refusals': len(checks)})


def contracts(check):
    sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    receipt = OUT/'load-shape-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = {'freeze': STAGE/'freeze.json', 'source-binding': STAGE/'source-binding.json',
        'study': STAGE/'results/study.json', 'audit': STAGE/'results/audit.json',
        'analysis': OUT/'load-shape-analysis.json', 'slots': OUT/'load-shape-slots.csv'}
    units = {'length': 'm', 'force': 'N', 'root_moment': 'N*m', 'line_load': 'N/m', 'rigidity': 'N*m2', 'tip_displacement': 'm', 'cap_ratio': '1'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found += [{'code': 'load_shape_units_differ'}]
        return found
    artifacts, checks = [], []
    for name, path in payloads.items():
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:load-shape-bounds:1.0.0:'+name,
            'project_id': 'AE-03', 'artifact_type': 'ConditionalBeamLoadShapeBounds', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae03/load-shape-bounds/'+name+'/1.0.0', 'payload_path': str(path.relative_to(OWNER)),
            'payload_sha256': record.sha(path), 'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+record.sha(STAGE/'source-binding.json')], 'parent_artifact_ids': []},
            'limitations': [
                'All eight exposed authored spanwise cases and40cap slots retained;no new observation or independent specimen.',
                'Exact decimal reinterpretation of serialized geometry and partial source stiffness,not native binary64 identity or calibrated material interval.',
                'Finite load-density caps are authored. Fixed body loading is preserved;only prescribed aerodynamic load varies at fixed force/root moment.',
                'Capped extremizers are attained;uncapped density infimum/supremum are not attained by ordinary distributed loads. Atomic witnesses are relaxed measures only.',
                'Three inherited outside-domain cases remain. Bounds apply to the unprestressed linear beam operator,not actual rotating blades,qualified stress,fatigue or aircraft.',
                'Separate parsing and equilibrium/curvature audit shares written theory and source;no formal proof checker,physical validation,native/consumer admission,hardware,publication or operating authority.',
                'Earlier failures/outcomes remain immutable. Source export/fresh installation storage-gated;recovered laptop data not inspected or merged.']}
        found = errors(obj)
        if found:
            raise ValueError(found)
        target = OUT/('load-shape-'+name+'.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.exclusive(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['payload', 'producer', 'units']:
            fake = deepcopy(obj)
            if kind == 'payload':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['tip_displacement'] = 'N'
            found = errors(fake)
            if not found:
                raise ValueError('FND tamper accepted')
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts,
        'structured_tamper_refusals': len(checks), 'checks': checks,
        'new_dataset_issued': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.exclusive(receipt, result)
    print({'status': 'PASS', 'FND_artifacts': len(artifacts), 'tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    globals()[args.mode](args.check)
