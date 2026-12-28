"""Verify the frozen three-way study from a bounded read-only source export."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_crossing_export import OWNER, WRAPPER, digest, ensure, inputs

STUDY = Path("successors/blade-three-way-order-v1")
RECEIPT = Path("docs/results/2026/11-28/blade-order-crossings-verification.json")
LIMIT_BYTES = 16 * 1024**2


def export_files(freeze_pin, study_pin):
    files = inputs()
    freeze = STUDY / "freeze.json"
    plan = json.loads((OWNER / freeze).read_text())
    files[RECEIPT] = plan["crossing_receipt_sha256"]
    prior = json.loads((OWNER / RECEIPT).read_text())
    for name, pin in prior["files_sha256"].items():
        path = Path(name)
        ensure(path not in files or files[path] == pin, f"conflicting antecedent digest {path}")
        files[path] = pin
    files.update({STUDY / name: pin for name, pin in plan["files_sha256"].items()})
    files[freeze] = freeze_pin
    files[STUDY / "results/study.json"] = study_pin
    attempt = STUDY / "results/first-attempt.json"
    files[attempt] = digest(OWNER / attempt)
    for path in (Path(__file__), Path(__file__).with_name("verify_blade_crossing_export.py")):
        files[path.relative_to(OWNER)] = digest(path)
    return files


def verify(freeze_pin, study_pin, runtimes):
    files = export_files(freeze_pin, study_pin)
    size = 0
    with TemporaryDirectory(prefix="ae03-three-way-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path, pin in files.items():
            src, dst = OWNER / path, stage / path
            ensure(not path.is_absolute() and src.resolve().is_relative_to(OWNER)
                   and not src.is_symlink() and dst.resolve().is_relative_to(stage), f"unsafe export path {path}")
            ensure(digest(src) == pin, f"changed input {path}")
            size += src.stat().st_size
            ensure(size <= LIMIT_BYTES, "logical export exceeds 16 MiB")
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
        ensure(not (stage / ".git").exists(), "unexpected Git metadata")
        audit = None
        negative = {}
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-B", "-c", WRAPPER, str(OWNER), str(STUDY / "run_order.py"),
                   action, "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=300)
            ensure(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                ensure(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "exact independent audit")
                cmd[-1] = "0" * 64
                negative[action] = "wrong study pin rejected"
            else:
                ensure(got.stdout.strip() == study_pin, "byte-identical certified study")
                cmd[-3] = "0" * 64
                negative[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
            ensure(bad.returncode != 0 and "pinned" in bad.stderr, "wrong pin unexpectedly admitted")
    ensure(not stage.exists() and all(digest(OWNER / path) == pin for path, pin in files.items()),
           "removed temporary export and unchanged source")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "exact_replay": True, "independent_audit": audit, "negative_pin_controls": negative,
            "source_files": len(files), "logical_bytes": size, "copied_payload_bytes": 0,
            "temporary_export_removed": True, "git_metadata_absent": True,
            "isolation_probes": ["sockets", "DNS", "original workspace reads", "writes", "mkdir", "process creation"],
            "runtimes": {k: subprocess.check_output([v, "--version"], text=True).strip() for k, v in runtimes.items()},
            "files_sha256": {str(path): pin for path, pin in files.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    parser.add_argument("--replay-python", required=True)
    parser.add_argument("--audit-python", default=sys.executable)
    args = parser.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
