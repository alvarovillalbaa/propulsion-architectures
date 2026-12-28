"""Freeze, capture once, or replay the six authored fixed-point software cases."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"src"))
import blade_stress_history as model


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def inventory():
    names = ["README.md", "protocol.json", "matrix.json", "authored.py", "study.py",
             "src/blade_stress_history.py", "tests/test_history.py", "development-checks.json"]
    return {name: sha(HERE/name) for name in names}


def freeze():
    model._source()
    with (HERE/"freeze.json").open("xb") as stream:
        stream.write(model.encoded({"schema_version": "blade-history-source-freeze/1.0.0",
            "files": inventory(), "frozen_mechanics": model.PINS,
            "evidence_class": "authored_software_fixtures", "copied_source_bytes": 0}))


def validate_freeze():
    frozen = read(HERE/"freeze.json")
    model.require(frozen["files"] == inventory() and frozen["frozen_mechanics"] == model.PINS,
                  "frozen source or authored matrix changed")
    model._source()


def capture():
    validate_freeze()
    matrix = read(HERE/"matrix.json")
    model.require([r["history_id"] for r in matrix] == read(HERE/"protocol.json")["case_ids"], "registered matrix differs")
    destination = HERE/"results"/"handoff"
    destination.mkdir(parents=True, exist_ok=False)
    slots = []
    for index, request in enumerate(matrix):
        slot = {"history_id": request["history_id"], "request_sha256": model.digest(request),
                "request_locator": "matrix.json#/"+str(index)}
        try:
            history = model.produce(request)
            filename = str(index).zfill(2)+".json"
            pin = model.write_exclusive(destination/filename, history)
            slot.update(status=history["status"], file=filename, pin=pin)
        except Exception as exc:
            slot.update(status="error", error_type=type(exc).__name__, reason=str(exc))
        slots.append(slot)
    manifest = {"schema_version": "blade-history-handoff/1.0.0", "producer_version": model.VERSION,
                "producer_source_sha256": model.IMPLEMENTATION_SHA256, "freeze_sha256": sha(HERE/"freeze.json"),
                "matrix_sha256": sha(HERE/"matrix.json"), "slots": slots,
                "new_measurements": 0, "physical_validation": False,
                "origin_authenticity": "hashes do not authenticate caller provenance declarations"}
    with (destination/"manifest.json").open("xb") as stream:
        stream.write(model.encoded(manifest))
    return manifest


def check():
    validate_freeze()
    manifest = read(HERE/"results"/"handoff"/"manifest.json")
    matrix = read(HERE/"matrix.json")
    model.require(manifest["freeze_sha256"] == sha(HERE/"freeze.json") and
                  manifest["matrix_sha256"] == sha(HERE/"matrix.json") and len(manifest["slots"]) == len(matrix), "manifest source binding differs")
    for index, (request, slot) in enumerate(zip(matrix, manifest["slots"])):
        model.require(slot["history_id"] == request["history_id"] and slot["request_sha256"] == model.digest(request) and
                      slot["request_locator"] == "matrix.json#/"+str(index), "request binding differs")
        try:
            result = model.produce(request)
        except Exception as exc:
            model.require(slot["status"] == "error" and slot["error_type"] == type(exc).__name__ and slot["reason"] == str(exc), "error replay differs")
        else:
            raw = model.encoded(result)
            expected_pin = {"payload_sha256": hashlib.sha256(raw).hexdigest(), "payload_bytes": len(raw),
                            "producer_version": model.VERSION, "source_sha256": result["source_sha256"],
                            **{key: result[key] for key in ("history_id", "component_id", "configuration_sha256", "material_point_sha256")}}
            model.require(slot["status"] == result["status"] and
                          (HERE/"results"/"handoff"/slot["file"]).read_bytes() == raw and
                          slot["file"] == str(index).zfill(2)+".json" and
                          slot["pin"] == expected_pin, "payload byte replay or complete pin differs")
    expected_manifest = {"schema_version": "blade-history-handoff/1.0.0", "producer_version": model.VERSION,
                         "producer_source_sha256": model.IMPLEMENTATION_SHA256, "freeze_sha256": sha(HERE/"freeze.json"),
                         "matrix_sha256": sha(HERE/"matrix.json"), "slots": manifest["slots"],
                         "new_measurements": 0, "physical_validation": False,
                         "origin_authenticity": "hashes do not authenticate caller provenance declarations"}
    model.require(manifest == expected_manifest, "complete manifest metadata replay differs")
    return {"status": "exact_byte_replay_passed", "slots": len(matrix)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "record", "check"))
    args = parser.parse_args()
    result = freeze() if args.action == "freeze" else capture() if args.action == "record" else check()
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
