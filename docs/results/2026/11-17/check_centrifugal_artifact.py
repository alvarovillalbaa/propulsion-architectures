"""Small FND envelope check, separate from domain/mechanics verification."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys


REPO = Path(__file__).resolve().parents[4]
STAGE = REPO / "successors/centrifugal-stiffening-v1"
PAYLOAD = STAGE / "results/study.json"
ARTIFACT = STAGE / "results/study.json.artifact.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError("duplicate JSON key: " + key)
            value[key] = item
        return value
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(path.read_bytes(), object_pairs_hook=pairs, parse_constant=constant)


def check(expected_freeze, capture):
    if sha(STAGE / "freeze.json") != expected_freeze:
        raise ValueError("external freeze digest differs")
    freeze, payload, claim = (read(STAGE / name) for name in
                              ("freeze.json", "results/study.json", "results/capture-claim.json"))
    for name, expected in freeze["files"].items():
        if sha(STAGE / name) != expected:
            raise ValueError("sealed scientific source changed: " + name)
    if payload.get("schema") != "ae03-centrifugal-stiffening-study/1.0.0" or payload.get("source_freeze_sha256") != expected_freeze:
        raise ValueError("first study identity/freeze differs")
    if claim.get("source_freeze_sha256") != expected_freeze or claim.get("status") != "started":
        raise ValueError("exclusive first-attempt claim differs")
    expected = {
        "schema_version": "0.1.0", "artifact_id": "ae03-centrifugal-stiffening-study-v1",
        "project_id": "AE-03", "artifact_type": "StaticCentrifugalStiffeningStudy",
        "producer_version": "1.0.0", "payload_path": "results/study.json",
        "payload_sha256": sha(PAYLOAD), "payload_schema": payload["schema"], "evidence_class": "derived",
        "units": {"length": "m", "force": "N", "moment": "N*m", "stress": "Pa", "energy": "J", "angle": "rad"},
        "provenance": {"created_at": claim["created_at"], "producer_revision": "sha256:" + freeze["files"]["study.py"],
                       "source_refs": ["urn:sha256:" + expected_freeze,
                                       "urn:sha256:" + freeze["files"]["source-contract.json"]],
                       "parent_artifact_ids": []},
        "limitations": ["Authored prescribed-load static beam mechanism with source-parameterized partial material properties.",
                        "FND validates envelope/payload integrity, not continuum mechanics, material qualification or physical performance.",
                        "No qualified strength, fatigue life, aerodynamic feedback, rotor readiness or operating authority."]}
    sys.path.insert(0, str(REPO.parent / "research-contracts/src"))
    from research_contracts import validate, verify_payloads
    def verify(value):
        return validate(value, "artifact", root=STAGE) + verify_payloads(value, root=STAGE)
    errors = verify(expected)
    if errors:
        raise ValueError(errors)
    denials = 0
    for key, value in (("payload_sha256", "0" * 64), ("payload_path", "../escape.json"), ("evidence_class", "unqualified_measurement")):
        bad = deepcopy(expected)
        bad[key] = value
        if not verify(bad):
            raise AssertionError("FND accepted altered " + key)
        denials += 1
    if capture:
        with ARTIFACT.open("x") as stream:
            stream.write(json.dumps(expected, sort_keys=True, indent=2) + "\n")
    if read(ARTIFACT) != expected:
        raise ValueError("first artifact identity/source/evidence fields differ")
    return {"status": "PASS_ENVELOPE_ONLY", "FND_envelopes": 1, "tamper_denials": denials,
            "payload_sha256": sha(PAYLOAD), "artifact_sha256": sha(ARTIFACT),
            "domain_physics_verified_by_FND": False, "dependencies_installed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(args.freeze_sha256, args.capture), sort_keys=True))
