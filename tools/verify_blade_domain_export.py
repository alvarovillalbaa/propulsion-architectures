"""Verify the blade-domain threshold from a bounded read-only source tree."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_crossing_export import OWNER, WRAPPER, digest, ensure

STUDY = Path("successors/blade-domain-reversal-v1")
RECEIPT = Path("docs/results/2026/12-02/blade-three-way-order-verification.json")


def export_files(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    ensure(digest(OWNER / freeze) == freeze_pin, "pinned domain reversal method")
    method = json.loads((OWNER / freeze).read_text())
    ensure(digest(OWNER / RECEIPT) == method["three_way_receipt_sha256"], "pinned three-way receipt")
    source = json.loads((OWNER / RECEIPT).read_text())["files_sha256"]
    files = {Path(p): h for p, h in source.items()}
    files[RECEIPT] = method["three_way_receipt_sha256"]
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    files[freeze] = freeze_pin
    files[STUDY / "results/study.json"] = study_pin
    first = STUDY / "results/first-attempt.json"
    files[first] = digest(OWNER / first)
    for path in (Path(__file__).resolve(), OWNER / "tools/verify_blade_crossing_export.py"):
        files[path.relative_to(OWNER)] = digest(path)
    return files


def verify(freeze_pin, study_pin, runtimes):
    files = export_files(freeze_pin, study_pin)
    size = sum((OWNER / p).stat().st_size for p in files)
    ensure(size <= 16 * 1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae03-domain-order-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for path, pin in files.items():
            src, dst = OWNER / path, stage / path
            ensure(src.resolve() == src and src.is_relative_to(OWNER) and ".git" not in path.parts
                   and digest(src) == pin, "confined verified source")
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            ensure(digest(dst) == pin, "same staged source bytes")
        ensure(not (stage / ".git").exists(), "no Git metadata")
        audit, negatives = None, {}
        entry = str(STUDY / "run_domain.py")
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=600)
            ensure(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                ensure(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0" * 64
                negatives[action] = "wrong study pin rejected"
            else:
                ensure(got.stdout.strip() == study_pin, "byte-identical domain reversal replay")
                cmd[-3] = "0" * 64
                negatives[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            ensure(bad.returncode != 0 and "pinned" in bad.stderr, "wrong pin unexpectedly admitted")
            print(f"Gitless domain reversal {action} passed", file=sys.stderr, flush=True)
    ensure(not Path(tmp).exists() and all(digest(OWNER / p) == h for p, h in files.items()),
           "temporary export removed and original bytes retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "wrong_pin_controls": negatives, "source_files": len(files), "logical_bytes": size,
            "payload_bytes_copied": 0, "gitless": True, "temporary_export_removed": True, "denial_probes_per_process": 6,
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()},
            "files_sha256": {str(src): h for src, h in files.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
