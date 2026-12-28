"""Verify the Hunter held-out pitch predictions in a Gitless stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER / "successors/hunter-held-out-pitch-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    ensure(digest(freeze) == freeze_pin, "pinned held-out pitch freeze")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / p: h for p, h in method["source_sha256"].items()}
    paths.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    first = STUDY / "results/first-attempt.json"
    paths.update({freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first)})
    for path in (Path(__file__).resolve(), Path(__file__).with_name("verify_blade_domain_export.py").resolve()):
        paths[path] = digest(path)
    size = sum(path.stat().st_size for path in paths)
    ensure(size < 2*1024**2, "bounded hardlink stage")
    with TemporaryDirectory(prefix="ae03-hunter-holdout-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in paths.items():
            path = src.relative_to(OWNER)
            ensure(src.resolve() == src and ".git" not in path.parts and digest(src) == expected, "confined verified inputs")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            ensure(digest(dst) == expected, "identical staged sources")
        ensure(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_holdout.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=360)
            ensure(got.returncode == 0, got.stderr)
            cmd[-3 if action == "replay" else -1] = "0"*64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            ensure(bad.returncode != 0 and "pinned held-out pitch" in bad.stderr, "incorrect pin rejected")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
    audit = json.loads(independent)
    ensure(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
           "byte-identical replay and independent exact audit")
    ensure(not stage.exists() and all(digest(src) == h for src, h in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "gitless": True, "wrong_pin_controls": {"replay": "freeze", "audit": "study"},
            "denial_probes_per_process": 6, "source_files": len(paths), "logical_source_bytes": size,
            "payload_bytes_copied": 0, "temporary_export_removed": True,
            "files_sha256": {str(src.relative_to(OWNER)): h for src, h in paths.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    report = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(report, sort_keys=True, indent=2))
