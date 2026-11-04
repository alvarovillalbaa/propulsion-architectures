"""Validate using the released FND-01; optional existing dependencies are read-only."""
import argparse
from copy import deepcopy
import importlib.metadata
import hashlib
import json
from pathlib import Path
import sys
from common import ROOT, read, sha, write


def check(repository):
    sys.path.insert(0,str(repository.resolve()/'src'))
    from research_contracts import validate, validate_bundle
    from jsonschema import Draft202012Validator
    envelopes=0
    for path in sorted((ROOT/'results/contracts-v2').glob('*.json')):
        if path.name=='bundle.json':continue
        kind='artifact' if path.name.endswith('.artifact.json') else 'result' if path.name.endswith('.result.json') else path.stem
        errors=validate(read(path),kind,root=ROOT)
        if errors:raise ValueError((path.name,errors))
        envelopes+=1
    bundle=read('results/contracts-v2/bundle.json')
    errors=validate_bundle(bundle,root=ROOT)
    if errors:raise ValueError(errors)
    # Validate every arm's cross-record identity, not just one representative.
    result_paths=sorted((ROOT/'results/contracts-v2').glob('*.result.json'))
    for path in result_paths:
        candidate=deepcopy(bundle);candidate['result']=read(path)
        errors=validate_bundle(candidate,root=ROOT)
        if errors:raise ValueError((path.name,errors))
    bad=deepcopy(bundle);bad['result']['arm_id']='unknown'
    assert validate_bundle(bad,root=ROOT)
    artifact=read('results/contracts-v2/system-cards.artifact.json')
    bad=deepcopy(artifact);bad['payload_sha256']='0'*64
    assert validate(bad,'artifact',root=ROOT)
    bad=deepcopy(artifact);bad['payload_path']='../escape.json'
    assert validate(bad,'artifact',root=ROOT)
    schema=read('schemas/component-card.schema.json');Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema)
    cards=list((ROOT/'component_cards').glob('*.json'))
    for path in cards:validator.validate(read(path))
    # Structural shape cannot detect all chain-specific missing ledger roles.
    assert not list(validator.iter_errors(read('tests/fixtures/invalid-card.json')))
    from propulsion_architectures import validate_card
    try:validate_card(read('tests/fixtures/invalid-card.json'))
    except ValueError:pass
    else:raise AssertionError('missing-role domain fixture accepted')
    bad=deepcopy(read(cards[0]));bad['units']['power']='kW'
    assert list(validator.iter_errors(bad))
    versions={name:importlib.metadata.version(name) for name in ('jsonschema','referencing')}
    return {'FND01_envelopes':envelopes,'linked_arm_bundles':len(result_paths),'tamper_rejections':3,
            'domain_cards_structural_and_semantic':len(cards),'dependencies':versions,
            'validator_revision_note':'FND-01 released checkout, read-only; no environment installed or modified',
            'schema_pins_verified':all(sha('schemas/fnd01/'+p.name)==hashlib.sha256(p.read_bytes()).hexdigest() for p in (repository/'src/research_contracts/schemas').glob('*.json'))}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--contracts-repo',type=Path,required=True);p.add_argument('--record',action='store_true');a=p.parse_args()
    r=check(a.contracts_repo)
    if a.record:write('docs/results/2026/11-04/contracts-v2.json',r)
    print(json.dumps(r))
