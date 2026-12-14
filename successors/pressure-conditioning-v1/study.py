"""Exclusive source freeze, externally pinned intake, complete36-row capture/replay."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path

import pressure_conditioning as m

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
STUDY_VERSION = "ae03/pressure-conditioning-study/1.0.0"
FILES = ("README.md", "pressure_conditioning.py", "study.py", "input-contract.json", "schema.json", "protocol.json",
         "test_conditioning.py", "test_study.py", "development-checks.json", "examples/T500-reference.unit.json",
         "examples/T700-all_high.unit.json")


def encoded(value):
    return m.canonical(value)+b"\n"


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded(value))


def read(path):
    # The36-row diagnostic may exceed the single-producer-packet byte limit.
    raw = path.read_bytes()
    m.require(len(raw) <= 2_000_000, "bounded study/manifest JSON required")
    value = json.loads(raw)
    m.canonical(value)
    return value


def inventory():
    return {name: m.raw_sha((HERE/name).read_bytes()) for name in FILES}


def matrix():
    contract = m.source_contract()
    protocol = read(HERE/"protocol.json")
    m.require(protocol["case_order"] == contract["case_order"] and len(contract["case_order"]) == 18 and
              len(set(contract["case_order"])) == 18 and protocol["work_profile_order"] == list(m.WORK_PROFILES) and
              protocol["work_profiles"] == m.WORK_PROFILES and protocol["scheduled_cases"] == 36 and
              protocol["schema_version"] == STUDY_VERSION, "registered complete36-case matrix changed")
    return [(case, work) for case in contract["case_order"] for work in protocol["work_profile_order"]]


def prior_bindings():
    path = OWNER/"successors/thermochemical-chain-v1/freeze.json"
    frozen = read(path)
    result = dict(frozen["files"])
    for name, expected in result.items():
        m.require(m.raw_sha((OWNER/name).read_bytes()) == expected, "prior frozen source changed: "+name)
    for name in ("freeze.json", "artifact.json", "results/study.json"):
        rel = "successors/thermochemical-chain-v1/"+name
        result[rel] = m.raw_sha((OWNER/rel).read_bytes())
    proof = m.source_contract()["domain_proof"]
    m.require(m.raw_sha((OWNER/proof["path"]).read_bytes()) == proof["raw_sha256"], "registered domain proof changed")
    result[proof["path"]] = proof["raw_sha256"]
    return result


def freeze_check():
    frozen = read(HERE/"freeze.json")
    m.require(frozen["schema_version"] == STUDY_VERSION and frozen["files"] == inventory(), "frozen consumer source/data changed")
    for name, expected in frozen["external_science"].items():
        m.require(m.raw_sha((OWNER/name).read_bytes()) == expected, "bound prior source/evidence changed: "+name)
    matrix()
    return frozen


def freeze():
    m.require(not (HERE/"results/study.json").exists() and not (HERE/"input-seal.json").exists(), "cannot freeze after main intake/capture")
    matrix()
    value = {"schema_version": STUDY_VERSION, "files": inventory(), "external_science": prior_bindings(),
             "frozen_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
             "registration": "Local reviewed computational source/protocol seal after exposed unit fixtures, before first registered EN02 outputs and36-case consumer capture; not external preregistration or independent observation.",
             "source_exports_or_repository_copies": 0,
             "data_exchange": "Two explicitly pinned exposed unit JSON payloads plus factual coefficient/reference data only."}
    write_new(HERE/"freeze.json", value)
    return {"status": "SOURCE_FROZEN", "files": len(value["files"]), "raw_sha256": m.raw_sha((HERE/"freeze.json").read_bytes())}


def child(root, name):
    m.require(type(name) is str and Path(name).name == name and name not in (".", ".."), "one-level registered artifact filename required")
    result = (root/name).resolve()
    m.require(result.parent == root.resolve(), "artifact escaped manifest directory")
    return result


def envelope_check(path, raw, payload, entry):
    m.require(m.raw_sha(path.read_bytes()) == entry["artifact_raw_sha256"], "producer sidecar raw hash differs")
    artifact = read(path)
    expected = {"schema_version": "0.1.0", "artifact_id": "EN-02:"+payload["payload_id"], "project_id": "EN-02",
                "artifact_type": "PureIdealGasReactionThermodynamics", "producer_version": m.SOURCE_VERSION,
                "payload_path": entry["payload_path"], "payload_sha256": m.raw_sha(raw), "payload_schema": m.SOURCE_VERSION,
                "evidence_class": "derived", "units": m.UNITS}
    m.require(all(artifact.get(key) == value for key,value in expected.items()) and
              artifact["provenance"]["producer_revision"] == payload["source"]["implementation_sha256"] and
              artifact["provenance"]["parent_artifact_ids"] == [] and
              artifact["provenance"]["source_refs"] == ["NIST-WebBook-SRD69-Shomate", "NIST-CODATA-SI-constants"] and
              artifact["limitations"] == payload["limits"], "producer artifact identity, source, evidence or units differ")


def typed_failure(value):
    m.fields(value, "type reason")
    m.require(type(value["type"]) is str and value["type"] and type(value["reason"]) is str,
              "typed failure class and string reason required")


def boundary_check(directory, boundary):
    """Typed failures remain evidence; complete claims require exact data/math."""
    m.require(type(boundary) is dict, "typed fit-boundary outcome required")
    if boundary.get("status") == "failed":
        m.fields(boundary, "status failure")
        typed_failure(boundary["failure"])
        return
    m.fields(boundary, "status path raw_sha256")
    m.require(boundary["status"] == "complete", "unsupported fit-boundary status")
    path = child(directory, boundary["path"])
    m.require(m.raw_sha(path.read_bytes()) == boundary["raw_sha256"], "producer fit-boundary raw binding differs")
    body = read(path)
    m.fields(body, "temperature_K species_id selected_branch lower_branch upper_branch upper_minus_lower interpretation")
    m.require(body["temperature_K"] == "700" and body["species_id"] == "O2_g" and
              body["selected_branch"] == "O2-700-2000" and type(body["interpretation"]) is str and body["interpretation"],
              "fit-boundary identity/interpretation differs")
    with m.localcontext(m.CONTEXT.copy()):
        branches = m.source_contract()["reference_card"]["species"]["O2_g"]["branches"]
        lower, upper = (m.shomate(branch, m.Decimal(700)) for branch in branches)
        for name, expected in (("lower_branch", lower), ("upper_branch", upper),
                               ("upper_minus_lower", {key: upper[key]-lower[key] for key in lower})):
            m.require(type(body[name]) is dict and set(body[name]) == set(expected), "complete fit-boundary numeric ledger required")
            for key, value in expected.items():
                m.near(m.num(body[name][key]), value, "O2 fit boundary/"+name+"/"+key)


def inspect_manifest(path, expected_raw_sha256):
    raw = path.read_bytes()
    m.require(type(expected_raw_sha256) is str and len(expected_raw_sha256) == 64 and
              m.raw_sha(raw) == expected_raw_sha256, "externally trusted producer receipt raw SHA differs")
    receipt = read(path)
    contract = m.source_contract()
    m.require(receipt["schema_version"] == m.SOURCE_VERSION and receipt["scheduled"] == receipt["attempted"] == 18 and
              receipt["case_order"] == contract["case_order"] and [row["case_id"] for row in receipt["outputs"]] == contract["case_order"] and
              receipt["new_measurements"] == receipt["new_independent_confirmatory_units"] == 0,
              "producer complete18-case denominator, identity or evidence differs")
    m.require(receipt["protocol_raw_sha256"] == contract["producer_protocol_sha256"] and
              receipt["schema_raw_sha256"] == contract["producer_schema_sha256"] and
              receipt["reference_card_sha256"] == contract["producer_source"]["reference_card_sha256"] and
              receipt["producer_implementation_sha256"] == contract["producer_source"]["implementation_sha256"], "producer receipt source/protocol differs")
    stage = path.parent.parent
    frozen_path = stage/"freeze.json"
    m.require(m.raw_sha(frozen_path.read_bytes()) == receipt["freeze_raw_sha256"], "producer freeze raw binding differs")
    frozen = read(frozen_path)
    m.require(receipt["protocol_canonical_sha256"] == m.digest(read(stage/"protocol.json")), "producer protocol semantic identity differs")
    for name, expected in frozen["files"].items():
        m.require(m.raw_sha((stage/name).read_bytes()) == expected, "producer frozen file changed: "+name)
    for name, expected in {"src/gas_thermodynamics_v1.py": contract["producer_source"]["implementation_sha256"],
                           "reference.json": contract["producer_source"]["reference_card_sha256"],
                           "schema.json": contract["producer_schema_sha256"], "protocol.json": contract["producer_protocol_sha256"]}.items():
        m.require(frozen["files"][name] == expected, "producer source freeze contradicts input contract")
    completed = failed = 0
    for row in receipt["outputs"]:
        if row["status"] == "failed":
            typed_failure(row["failure"])
            m.require(type(row["payload_written"]) is bool, "failed producer row lacks retained write status")
            failed += 1
            failed_path = child(path.parent, row["case_id"]+".json")
            if row["payload_written"]:
                m.require(m.raw_sha(failed_path.read_bytes()) == row["payload_raw_sha256"], "retained failed producer payload changed")
            else:
                m.require(row["payload_raw_sha256"] is None and not failed_path.exists(), "failed producer write metadata differs")
            continue
        m.require(row["status"] == "complete", "unsupported producer status")
        payload_path = child(path.parent, row["payload_path"])
        payload_raw = payload_path.read_bytes()
        payload = m.strict_json(payload_raw)
        m.require(len(payload_raw) == row["payload_bytes"] and m.raw_sha(payload_raw) == row["payload_raw_sha256"] and
                  m.digest(payload) == row["payload_canonical_sha256"] and payload["payload_id"] == row["payload_id"] and
                  payload["case_id"] == row["case_id"], "producer raw payload identity differs")
        envelope_check(child(path.parent, row["artifact_path"]), payload_raw, payload, row)
        completed += 1
    m.require(receipt["succeeded"] == completed and receipt["failed"] == failed and completed+failed == 18,
              "producer success/failure denominator differs")
    boundary_check(path.parent, receipt["fit_boundary"])
    return receipt


def register(path, expected_raw_sha256):
    freeze_check()
    receipt = inspect_manifest(path, expected_raw_sha256)
    value = {"schema_version": STUDY_VERSION, "producer_receipt_locator": os.path.relpath(path.resolve(), OWNER),
             "producer_receipt_raw_sha256": expected_raw_sha256, "producer_freeze_raw_sha256": receipt["freeze_raw_sha256"],
             "consumer_freeze_raw_sha256": m.raw_sha((HERE/"freeze.json").read_bytes()),
             "input_contract_raw_sha256": m.CONTRACT_SHA256, "scheduled_producer_cases": 18, "scheduled_consumer_cases": 36,
             "producer_fit_boundary": receipt["fit_boundary"],
             "outputs": receipt["outputs"], "registered_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
             "trust_boundary": "Explicit reviewed receipt SHA supplied outside payloads; local byte pins are not provenance authentication."}
    write_new(HERE/"input-seal.json", value)
    return {"status": "INPUTS_REGISTERED", "raw_sha256": m.raw_sha((HERE/"input-seal.json").read_bytes()),
            "producer_failed": receipt["failed"], "producer_diagnostic_failed": int(receipt["fit_boundary"]["status"] != "complete")}


def inputs(expected_seal_sha256):
    freeze_check()
    raw = (HERE/"input-seal.json").read_bytes()
    m.require(type(expected_seal_sha256) is str and len(expected_seal_sha256) == 64 and m.raw_sha(raw) == expected_seal_sha256,
              "externally reviewed input seal raw SHA differs")
    seal = read(HERE/"input-seal.json")
    m.require(seal["schema_version"] == STUDY_VERSION and seal["input_contract_raw_sha256"] == m.CONTRACT_SHA256 and
              seal["consumer_freeze_raw_sha256"] == m.raw_sha((HERE/"freeze.json").read_bytes()) and
              seal["scheduled_producer_cases"] == 18 and seal["scheduled_consumer_cases"] == 36, "consumer input/freeze identity differs")
    path = (OWNER/seal["producer_receipt_locator"]).resolve()
    receipt = inspect_manifest(path, seal["producer_receipt_raw_sha256"])
    m.require(receipt["outputs"] == seal["outputs"] and receipt["freeze_raw_sha256"] == seal["producer_freeze_raw_sha256"] and
              receipt["fit_boundary"] == seal["producer_fit_boundary"], "sealed producer outputs/freeze differ")
    return path.parent, seal


def diagnostic(expected_seal_sha256):
    directory, seal = inputs(expected_seal_sha256)
    producers = {row["case_id"]: row for row in seal["outputs"]}
    rows, lookup = [], {}
    for producer_case, work in matrix():
        case = producer_case+"-"+work
        producer = producers[producer_case]
        if producer["status"] == "failed":
            rows.append({"case_id": case, "producer_case_id": producer_case, "work_profile": work,
                         "status": "producer_failed", "producer_failure": producer["failure"]})
            continue
        try:
            result = m.evaluate(child(directory, producer["payload_path"]).read_bytes(), producer["payload_raw_sha256"], work)
            rows.append({"case_id": case, "producer_case_id": producer_case, "work_profile": work, "status": "complete", "result": result})
            lookup[case] = result
        except Exception as exc:
            rows.append({"case_id": case, "producer_case_id": producer_case, "work_profile": work, "status": "failed",
                         "failure": {"type": type(exc).__name__, "reason": str(exc)}})
    comparisons = []
    with m.localcontext(m.CONTEXT.copy()):
        for producer_case in m.source_contract()["case_order"]:
            ref = producer_case.split("-", 1)[0]+"-reference-reversible"
            for work in m.WORK_PROFILES:
                key = producer_case+"-"+work
                label = "reversible_pressure_invariance" if work == "reversible" else "authored_loss_penalty"
                if key not in lookup or ref not in lookup:
                    comparisons.append({"case_id": key, "comparison": label, "status": "unavailable"})
                    continue
                a, b = lookup[key]["work_heat_entropy"], lookup[ref]["work_heat_entropy"]
                loss = m.num(a["conditioning_loss_J_mol"])
                residual = m.num(a["net_available_work_J_mol"])-m.num(b["net_available_work_J_mol"])+loss
                ok = abs(residual) <= m.Decimal("1e-60") and loss >= 0
                comparisons.append({"case_id": key, "comparison": label, "status": "passed" if ok else "failed",
                                    "net_work_residual_J_mol": m.text(residual)})
    return {"schema_version": STUDY_VERSION, "input_seal_raw_sha256": expected_seal_sha256,
            "consumer_freeze_raw_sha256": m.raw_sha((HERE/"freeze.json").read_bytes()),
            "protocol_raw_sha256": m.raw_sha((HERE/"protocol.json").read_bytes()), "input_contract_raw_sha256": m.CONTRACT_SHA256,
            "producer_receipt_raw_sha256": seal["producer_receipt_raw_sha256"],
            "producer_fit_boundary": seal["producer_fit_boundary"],
            "scheduled_cases": 36, "attempted_cases": len(rows), "completed_cases": len(lookup),
            "failed_cases": sum(row["status"] == "failed" for row in rows),
            "producer_failed_cases": sum(row["status"] == "producer_failed" for row in rows),
            "scheduled_comparisons": 36, "comparisons": comparisons, "rows": rows,
            "new_measurements": 0, "independent_confirmatory_units": 0,
            "claim_limit": "State-function reference identity and authored directional work-loss accounting; no empirical/device/aircraft or environmental-exergy validation."}


def artifact(path, result):
    return {"schema_version": "0.1.0", "artifact_id": "ae03-pressure-conditioning-study-v1", "project_id": "AE-03",
            "artifact_type": "SameTemperaturePressureConditioningStudy", "producer_version": m.VERSION,
            "payload_path": path.name, "payload_sha256": m.raw_sha(path.read_bytes()), "payload_schema": STUDY_VERSION,
            "evidence_class": "derived", "units": m.UNITS,
            "provenance": {"source_refs": ["urn:sha256:"+result["producer_receipt_raw_sha256"], "urn:sha256:"+m.CONTRACT_SHA256],
                           "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                           "producer_revision": m.IMPLEMENTATION_SHA256,
                           "parent_artifact_ids": list(dict.fromkeys("EN-02:"+row["result"]["producer_payload_id"] for row in result["rows"] if row["status"] == "complete"))},
            "limitations": [result["claim_limit"], "Central fit values and authored work efficiencies have no physical uncertainty model."]}


def capture(expected_seal_sha256, check=False):
    result = diagnostic(expected_seal_sha256)
    path = HERE/"results/study.json"
    sidecar = HERE/"results/study.json.artifact.json"
    if check:
        m.require(path.read_bytes() == encoded(result), "first36-row scientific result changed")
        actual, expected = read(sidecar), artifact(path, result)
        expected["provenance"]["created_at"] = actual.get("provenance", {}).get("created_at")
        m.require(actual == expected and type(expected["provenance"]["created_at"]) is str, "consumer artifact identity/source/evidence changed")
    else:
        m.require(not path.exists() and not sidecar.exists(), "first main evidence overwrite refused")
        write_new(path, result)
        write_new(sidecar, artifact(path, result))
    return {"status": "PASS_EXACT_REPLAY" if check else "FIRST_CAPTURE_RETAINED", "scheduled": 36,
            "completed": result["completed_cases"], "failed": result["failed_cases"], "producer_failed": result["producer_failed_cases"],
            "comparisons_failed": sum(c["status"] == "failed" for c in result["comparisons"]),
            "comparisons_unavailable": sum(c["status"] == "unavailable" for c in result["comparisons"]),
            "producer_diagnostic_failed": int(result["producer_fit_boundary"]["status"] != "complete"),
            "raw_sha256": m.raw_sha(path.read_bytes())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("freeze", "check-bindings", "register", "record", "check"))
    parser.add_argument("--producer-receipt", type=Path)
    parser.add_argument("--expected-producer-receipt-sha256")
    parser.add_argument("--expected-input-seal-sha256")
    args = parser.parse_args()
    if args.operation == "freeze": result = freeze()
    elif args.operation == "check-bindings": result = {"status": "PASS_BINDINGS", "files": len(freeze_check()["files"])}
    elif args.operation == "register":
        m.require(args.producer_receipt is not None, "explicit producer receipt path required")
        result = register(args.producer_receipt, args.expected_producer_receipt_sha256)
    else: result = capture(args.expected_input_seal_sha256, check=args.operation == "check")
    print(m.canonical(result).decode())
    if any(result.get(k, 0) for k in ("failed", "producer_failed", "comparisons_failed", "comparisons_unavailable", "producer_diagnostic_failed")):
        raise SystemExit(1)


if __name__ == "__main__": main()
