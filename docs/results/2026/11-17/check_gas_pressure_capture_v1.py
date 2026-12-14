"""Read retained18-to36 artifacts; independently check math and full denominators."""

import argparse
import hashlib
import json
from pathlib import Path

import check_gas_pressure_v1 as gas
import check_pressure_conditioning_v1 as pressure

HELPERS = {"check_gas_pressure_v1.py": "2314cb6ae105176b2a03fb7dd21f40f17d04bda40b688da652177f41df8e9139",
           "check_pressure_conditioning_v1.py": "d4c017e353ea1dc5c8ee985df31ed5c746e6aa9a3d01c0f3092433a856fb4a4d"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def child(root, name):
    gas.require(type(name) is str and Path(name).name == name and name not in ("", ".", ".."),
                "one-level artifact filename required")
    path = (root/name).resolve()
    gas.require(path.parent == root.resolve(), "artifact locator escaped selected directory")
    return path


def typed_failure(value):
    gas.require(type(value) is dict and set(value) == {"type", "reason"} and
                type(value["type"]) is str and bool(value["type"]) and type(value["reason"]) is str,
                "typed retained failure required; empty original exception text is allowed")


@gas.private
def fit_boundary(directory, outcome, card, audit):
    if outcome.get("status") == "failed":
        gas.require(set(outcome) == {"status", "failure"}, "contradictory failed fit diagnostic")
        typed_failure(outcome["failure"])
        return False
    gas.require(set(outcome) == {"status", "path", "raw_sha256"} and outcome["status"] == "complete",
                "complete fit-boundary binding required")
    path = child(directory, outcome["path"])
    audit.equal("fit_boundary.raw_sha256", sha(path), outcome["raw_sha256"])
    body = read(path)
    audit.equal("fit_boundary.identity", (body["temperature_K"], body["species_id"], body["selected_branch"]),
                ("700", "O2_g", "O2-700-2000"))
    values = []
    for branch in card["species"]["O2_g"]["branches"]:
        cp, h, anchor, increment = gas.rational_properties(branch["coefficients"], "700")
        values.append({"cp_J_mol_K": gas.rational_to_decimal(cp), "h_J_mol": gas.rational_to_decimal(h),
                       "h_reference_298_J_mol": gas.rational_to_decimal(anchor),
                       "h_increment_J_mol": gas.rational_to_decimal(increment),
                       "s_standard_J_mol_K": gas.entropy(branch["coefficients"], "700")})
    for name, expected in (("lower_branch", values[0]), ("upper_branch", values[1]),
                           ("upper_minus_lower", {key: values[1][key]-values[0][key] for key in values[0]})):
        audit.equal("fit_boundary."+name+".fields", sorted(body[name]), sorted(expected))
        for key, want in expected.items():
            audit.close("fit_boundary."+name+"."+key, body[name][key], want)
    return True


def freeze_files(stage, audit, label):
    frozen = read(stage/"freeze.json")
    for name, wanted in frozen["files"].items():
        audit.equal(label+".freeze."+name, sha(stage/name), wanted)
    return frozen


@gas.private
def check_capture(reference, receipt_path, receipt_pin, result_path, result_pin):
    gas.require(sha(receipt_path) == receipt_pin and sha(result_path) == result_pin,
                "explicit externally supplied first-result raw pins required")
    card = gas.read_reference(reference)
    audit = gas.Audit()
    receipt, result = read(receipt_path), read(result_path)
    source_stage, consumer_stage = receipt_path.parent.parent, result_path.parent.parent
    freeze_files(source_stage, audit, "producer")
    freeze_files(consumer_stage, audit, "consumer")
    audit.equal("producer.freeze_raw", sha(source_stage/"freeze.json"), receipt["freeze_raw_sha256"])
    audit.equal("consumer.freeze_raw", sha(consumer_stage/"freeze.json"), result["consumer_freeze_raw_sha256"])
    order = ["T"+temp+"-"+profile for temp in ("500", "700", "1000") for profile in gas.PROFILES]
    audit.equal("producer.case_order", receipt["case_order"], order)
    audit.equal("producer.output_order", [x["case_id"] for x in receipt["outputs"]], order)
    audit.equal("producer.denominator", (receipt["scheduled"], receipt["attempted"]), (18, 18))
    audit.equal("producer.reference", receipt["reference_card_sha256"], gas.REFERENCE_SHA256)
    source_code = sha(source_stage/"src/gas_thermodynamics_v1.py")
    audit.equal("producer.code", receipt["producer_implementation_sha256"], source_code)
    payloads, failures = {}, {}
    for entry in receipt["outputs"]:
        case = entry["case_id"]
        if entry["status"] == "failed":
            typed_failure(entry["failure"])
            gas.require(type(entry["payload_written"]) is bool, "explicit partial-write status required")
            path = child(receipt_path.parent, case+".json")
            if entry["payload_written"]:
                audit.equal(case+".partial_raw", sha(path), entry["payload_raw_sha256"])
            else:
                audit.equal(case+".unwritten_raw", entry["payload_raw_sha256"], None)
                audit.equal(case+".unwritten_absent", path.exists(), False)
            failures[case] = entry["failure"]
            continue
        gas.require(entry["status"] == "complete", "typed producer outcome required")
        path = child(receipt_path.parent, entry["payload_path"])
        value = read(path)
        audit.equal(case+".raw", sha(path), entry["payload_raw_sha256"])
        audit.equal(case+".canonical", gas.digest(value), entry["payload_canonical_sha256"])
        audit.equal(case+".bytes", path.stat().st_size, entry["payload_bytes"])
        audit.equal(case+".identity", (value["case_id"], value["payload_id"]), (case, entry["payload_id"]))
        temp, profile = case[1:].split("-", 1)
        audit.equal(case+".registered_conditions", (value["conditions"]["temperature_K"],
                    value["conditions"]["species_pressures_Pa"]), (temp, dict(zip(gas.SPECIES, gas.PROFILES[profile]))))
        audit.equal(case+".code", value["source"]["implementation_sha256"], source_code)
        audit.equal(case+".basis", value["reaction_basis"], {"H2_consumed_mol":"1", "O2_consumed_mol":"0.5",
                    "H2O_produced_mol":"1", "electron_mol":"2"})
        gas.check_producer(value, card, audit)
        sidecar_path = child(receipt_path.parent, entry["artifact_path"])
        audit.equal(case+".sidecar_raw", sha(sidecar_path), entry["artifact_raw_sha256"])
        sidecar = read(sidecar_path)
        audit.equal(case+".sidecar_payload", sidecar["payload_sha256"], sha(path))
        audit.equal(case+".sidecar_identity", (sidecar["project_id"], sidecar["artifact_id"]), ("EN-02", "EN-02:"+value["payload_id"]))
        payloads[case] = (value, entry["payload_raw_sha256"])
    audit.equal("producer.success_counts", (receipt["succeeded"], receipt["failed"]), (len(payloads), len(failures)))
    boundary_complete = fit_boundary(receipt_path.parent, receipt["fit_boundary"], card, audit)
    expected_cases = [case+"-"+work for case in order for work in ("reversible", "lossy")]
    audit.equal("consumer.order", [r["case_id"] for r in result["rows"]], expected_cases)
    audit.equal("consumer.denominator", (result["scheduled_cases"], result["attempted_cases"]), (36, 36))
    audit.equal("consumer.producer_pin", result["producer_receipt_raw_sha256"], receipt_pin)
    audit.equal("consumer.fit_boundary", result["producer_fit_boundary"], receipt["fit_boundary"])
    complete, consumer_failed, upstream_failed = {}, {}, {}
    consumer_code = sha(consumer_stage/"pressure_conditioning.py")
    for row in result["rows"]:
        case, upstream, work = row["case_id"], row["producer_case_id"], row["work_profile"]
        audit.equal(case+".case_binding", case, upstream+"-"+work)
        if upstream in failures:
            audit.equal(case+".status", row["status"], "producer_failed")
            audit.equal(case+".source_failure", row["producer_failure"], failures[upstream])
            upstream_failed[case] = row["producer_failure"]
        elif row["status"] == "failed":
            typed_failure(row["failure"])
            consumer_failed[case] = row["failure"]
        else:
            audit.equal(case+".status", row["status"], "complete")
            value = row["result"]
            audit.equal(case+".consumer_code", value["consumer_code_sha256"], consumer_code)
            pressure.check_consumer(value, *payloads[upstream], card, audit)
            complete[case] = value
    audit.equal("consumer.outcome_counts", (result["completed_cases"], result["failed_cases"], result["producer_failed_cases"]),
                (len(complete), len(consumer_failed), len(upstream_failed)))
    audit.equal("comparison.order", [c["case_id"] for c in result["comparisons"]], expected_cases)
    audit.equal("comparison.denominator", (result["scheduled_comparisons"], len(result["comparisons"])), (36, 36))
    for item in result["comparisons"]:
        case = item["case_id"]
        baseline = case.split("-", 1)[0]+"-reference-reversible"
        if case not in complete or baseline not in complete:
            audit.equal(case+".comparison_unavailable", item["status"], "unavailable")
        else:
            audit.equal(case+".comparison_status", item["status"], "passed")
            audit.close(case+".paired_residual", item["net_work_residual_J_mol"], 0)
    all_complete = boundary_complete and len(payloads) == 18 and len(complete) == 36
    return {"arithmetic_reconstruction_pass": not audit.errors, "all_required_science_complete": all_complete,
            "producer_slots":18, "producer_complete":len(payloads), "producer_failures":failures,
            "fit_boundary_complete":boundary_complete, "consumer_slots":36, "consumer_complete":len(complete),
            "consumer_failures":consumer_failed, "propagated_producer_failures":upstream_failed,
            "comparisons":audit.comparisons, "maximum_absolute_difference":str(audit.maximum_absolute_difference),
            "errors":audit.errors, "producer_receipt_raw_sha256":receipt_pin, "consumer_result_raw_sha256":result_pin,
            "result":"FAIL_RECONSTRUCTION" if audit.errors else ("PASS_COMPLETE_REFERENCE_MATRIX" if all_complete else "RETAINED_SCIENTIFIC_FAILURE")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--producer-receipt", type=Path, required=True)
    parser.add_argument("--producer-receipt-sha256", required=True)
    parser.add_argument("--consumer-result", type=Path, required=True)
    parser.add_argument("--consumer-result-sha256", required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    for name, wanted in HELPERS.items():
        gas.require(sha(Path(__file__).parent/name) == wanted, "independent helper source changed")
    report = check_capture(args.reference, args.producer_receipt, args.producer_receipt_sha256,
                           args.consumer_result, args.consumer_result_sha256)
    report.update(checker_sha256=sha(Path(__file__)), helper_sha256=HELPERS,
                  scope="Read-only retained-artifact reconstruction and complete matrix/failure accounting; no project imports, study rerun, empirical validation or rights grant.")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps(report, sort_keys=True, allow_nan=False))
    if report["result"] != "PASS_COMPLETE_REFERENCE_MATRIX":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
