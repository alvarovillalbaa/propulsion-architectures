"""Derived FND correction artifacts and explicit semantic refusal controls."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/bending-dynamics-v1'
CORRECTION = STAGE / 'presentation-v1.0.1'
OUT = OWNER / 'docs/results/2026/11-20'
spec = importlib.util.spec_from_file_location('_bd_correction', CORRECTION / 'correct.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
FREEZE = '68d27ce35e5c48d2fcf1f08831210d4062ec68f8028d02fd4f4a0611a16773c6'
REPORT = 'cea743cf89343dd847c3ee5bea938b424082f34397722068233c68b23ba198b7'


def semantic_errors(report):
    found = []
    exact = source.load(STAGE / 'results/study.json')['operators']
    if len(report['canonical_operator_rows']) != len(exact):
        return [{'code': 'corrected_operator_coverage_differs'}]
    for row, operator in zip(report['canonical_operator_rows'], exact, strict=True):
        upper = F(row['frequency_upper_up_6dp_Hz'])
        value = F(operator['frequency_Hz_interval'][1])
        if row['operator_id'] != operator['operator_id'] or upper < value or upper - value >= F(1, 10 ** 6):
            found.append({'code': 'corrected_upper_not_outward_minimal'})
    if report['limits']['physical_validation'] or report['limits']['exact_model_outputs_changed'] or not report['original_bytes_preserved']:
        found.append({'code': 'correction_scope_claim_differs'})
    return found


def main(check):
    path = CORRECTION / 'results/correction.json'
    report, raw = source.result(FREEZE)
    if source.sha(path) != REPORT or path.read_bytes() != source.encoded(report) or semantic_errors(report):
        raise ValueError('accepted correction differs')
    if (OWNER / report['corrected_csv']['path']).read_bytes() != raw:
        raise ValueError('corrected CSV differs')
    sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    target = OUT / 'bending-dynamics-presentation-fnd-v1.0.1.json'
    created = source.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units = source.load(STAGE / 'protocol.json')['unit_roles']
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'presentation_units_differ'})
        return found
    artifacts, controls = [], []
    for name, payload in [('report', path), ('operators', OWNER / report['corrected_csv']['path'])]:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-03:bending-dynamics:presentation:1.0.1:' + name,
            'project_id': 'AE-03', 'artifact_type': 'CorrectedOutwardFrequencyPresentation', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'ae03/bending-dynamics/presentation/' + name + '/1.0.1', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': source.sha(payload), 'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + report['parent_study_sha256'], 'urn:sha256:' + report['parent_analysis_sha256']], 'parent_artifact_ids': []},
            'limitations': ['Corrects17inward six-decimal upper displays;all exact roots,scientific model outputs,decisions and first artifacts are unchanged.',
                'Canonical operator presentation supersedes only the first operator table and analysis upper-display field. Other six first tables remain canonical.',
                'All original source/model/domain limits remain;no new measurement,physical validation,exact continuum eigenvalue,native admission or operating authority.']}
        if errors(obj):
            raise ValueError(errors(obj))
        artifact_path = OUT / ('bending-dynamics-presentation-' + name + '-v1.0.1.artifact.json')
        if check:
            if artifact_path.read_bytes() != source.encoded(obj):
                raise ValueError('presentation FND artifact differs')
        else:
            with artifact_path.open('xb') as stream:
                stream.write(source.encoded(obj))
        artifacts.append({'path': artifact_path.name, 'sha256': source.sha(artifact_path)})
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
                raise ValueError('presentation FND forgery accepted')
            controls.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    semantic = []
    for kind in ['inward_upper', 'drop_operator', 'claim_physical_validation']:
        fake = deepcopy(report)
        if kind == 'inward_upper':
            fake['canonical_operator_rows'][0]['frequency_upper_up_6dp_Hz'] = '0'
        elif kind == 'drop_operator':
            fake['canonical_operator_rows'].pop()
        else:
            fake['limits']['physical_validation'] = True
        found = semantic_errors(fake)
        if not found:
            raise ValueError('presentation semantic forgery accepted')
        semantic.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'generic_tamper_refusals': 6, 'semantic_refusals': 3,
        'checks': controls, 'semantic_checks': semantic, 'exact_model_outputs_changed': False, 'physical_validation': False}
    if check:
        if target.read_bytes() != source.encoded(result):
            raise ValueError('presentation FND replay differs')
    else:
        with target.open('xb') as stream:
            stream.write(source.encoded(result))
    print(json.dumps({'status': 'PASS', 'artifacts': 2, 'generic_refusals': 6, 'semantic_refusals': 3}))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    main(cli.parse_args().check)
