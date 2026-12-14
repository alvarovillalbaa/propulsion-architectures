"""Public spanwise mechanics CLI and exclusively retained authored diagnostics."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE/"src"), str(HERE)]
from spanwise_blade import evaluate
from fixtures import cases
from source_manifest import sources


def encoded(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    raw = path.read_bytes()
    if len(raw) > 2*1024*1024:
        raise ValueError("bounded JSON file exceeded")
    def pairs(values):
        record = {}
        for key, value in values:
            if key in record:
                raise ValueError("duplicate JSON key")
            record[key] = value
        return record
    def invalid(value):
        raise ValueError("nonfinite JSON number")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def baseline():
    unique = {}
    for stage in ("pilot", "main"):
        protocol = load(ROOT/f"experiments/{stage}-v2-protocol.json")
        for name, expected in protocol["source_bindings"].items():
            if sha(ROOT/name) != expected:
                raise ValueError("old frozen binding changed: "+name)
            unique[name] = expected
        if sha(ROOT/protocol["input_path"]) != protocol["input_sha256"]:
            raise ValueError("old frozen mission input changed")
    return len(unique)


def freeze():
    baseline()
    value = {"protocol_id": "ae03-spanwise-blade-v1-exploratory", "source_sha256": sources(),
             "freeze_method": "exclusive local source manifest; no Git commit/publication performed",
             "first_outcomes_not_yet_recorded": True,
             "source_export_execution": "not_run_storage_gate"}
    with (HERE/"freeze.json").open("x") as stream:
        stream.write(encoded(value))


def diagnostic():
    count = baseline()
    frozen = load(HERE/"freeze.json")
    if frozen["source_sha256"] != sources():
        raise ValueError("successor source drift; retain first evidence and create a successor")
    protocol = load(HERE/"protocol.json")
    requests = cases()
    rows = []
    for slot in protocol["slots"]:
        request = requests[slot["case"]]
        result = evaluate(request)
        if result["status"] != slot["expected_status"]:
            raise ValueError("unexpected authored case status: "+slot["case"])
        if result["qualified_allowable_stress_Pa"] is not None or result["strength_assessment"] != "not_available":
            raise ValueError("partial material evidence was promoted")
        rows.append({"case": slot["case"], "input": request, "result": result})
    return {"protocol_id": protocol["protocol_id"], "stage": protocol["stage"],
            "scheduled_cases": len(protocol["slots"]), "attempted_cases": len(rows),
            "status_counts": dict(Counter(row["result"]["status"] for row in rows)),
            "source_sha256": sources(), "freeze_sha256": sha(HERE/"freeze.json"),
            "old_frozen_source_bindings_verified": count,
            "rows": rows, "independent_holdout": False, "new_measurements": 0,
            "strength_assessment": "not_available", "physical_feasibility": "not_established",
            "source_export_execution": "not_run_storage_gate", "flight_authority": "none"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if sum((bool(args.input), args.freeze, args.record, args.check)) != 1:
        parser.error("choose input, freeze, record or check")
    try:
        if args.input:
            print(encoded(evaluate(load(args.input))), end="")
        elif args.freeze:
            freeze()
            print("Spanwise sources frozen locally; no outcomes yet recorded")
        else:
            result = diagnostic()
            target = HERE/"results/diagnostic.json"
            if args.record:
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("x") as stream:
                    stream.write(encoded(result))
            elif target.read_text() != encoded(result):
                raise ValueError("diagnostic differs; preserve first evidence and version changes")
            print(encoded({"status": "PASS", "cases": result["attempted_cases"],
                           "status_counts": result["status_counts"],
                           "strength_assessment": "not_available"}), end="")
    except (ValueError, OSError, UnicodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        raise SystemExit(2)
