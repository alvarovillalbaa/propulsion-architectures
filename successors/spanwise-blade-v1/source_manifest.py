"""Bind current source closure without copying it; export execution remains gated."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE/"src"))
from spanwise_blade import PINS, VERSION


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    paths = [ROOT/name for name in PINS]
    paths += [ROOT/"successors/propeller-material-v1/examples/screen.json"]
    paths += [*sorted(HERE.glob("*.py")), *sorted((HERE/"src").glob("*.py")),
              *sorted((HERE/"tests").glob("*.py")), *sorted((HERE/"examples").glob("*.json")),
              HERE/"README.md", HERE/"source-audit.md", HERE/"protocol.json"]
    return {str(path.relative_to(ROOT)): sha(path) for path in sorted(set(paths))}


def manifest():
    bound = sources()
    return {"model_version": VERSION, "manifest_integrity": "bound_current_files_only",
            "source_sha256": bound, "file_count": len(bound),
            "source_bytes": sum((ROOT/name).stat().st_size for name in bound),
            "storage_gate_sha256": sha(HERE/"results/storage-gate.json"),
            "gitless_source_export": "not_run_storage_gate", "network_denied_export": "not_run_storage_gate",
            "files_copied": 0, "fresh_installation": False,
            "scope": "Explicit current source/dependency/test closure only. Hash equality is not execution from a gitless export.",
            "next_verification": "After storage reserve passes, execute this exact bounded closure from a separate gitless, network-denied directory and retain a new verification receipt."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.write == args.check:
        parser.error("choose write or check")
    result = manifest()
    target = HERE/"results/source-manifest.json"
    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    elif result != json.loads(target.read_text()):
        raise SystemExit("source closure differs; preserve the first manifest and version the change")
    print(json.dumps({"manifest_integrity": "PASS", "file_count": result["file_count"],
                      "source_bytes": result["source_bytes"], "files_copied": 0,
                      "gitless_source_export": result["gitless_source_export"]}, sort_keys=True))
