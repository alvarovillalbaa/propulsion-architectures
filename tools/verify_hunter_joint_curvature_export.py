"""Verify the Hunter joint low-mode curvature result in a Gitless stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure as need

STUDY = OWNER / "successors/hunter-joint-mode-curvature-v1"
PARENT = OWNER / "docs/results/2026/12-02/hunter-first-mode-curvature-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned joint curvature freeze")
    method = json.loads(freeze.read_bytes())
    pin = method["parent_receipt_sha256"]
    need(digest(PARENT) == pin, "pinned first-mode evidence")
    files = {OWNER / name: value for name, value in json.loads(PARENT.read_bytes())["files_sha256"].items()}
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    start = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files.update({PARENT: pin, freeze: freeze_pin, STUDY / "results/study.json": study_pin, start: digest(start), tool: digest(tool)})
    size = sum(path.stat().st_size for path in files)
    need(size < 1024**2, "bounded input stage")
    with TemporaryDirectory(prefix="ae03-hunter-joint-curvature-", dir="/private/tmp") as name:
        stage = Path(name)
        for src, expected in files.items():
            relative = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in relative.parts and digest(src) == expected, "confined pinned Hunter source")
            target = stage / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, target)
            need(digest(target) == expected, "identical staged sources")
        need(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_joint_curvature.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            run = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=60)
            need(run.returncode == 0, run.stderr)
            if action == "audit":
                proof = json.loads(run.stdout)
                need(proof["status"] == "PASS" and proof["study_sha256"] == study_pin, "pinned independent audit")
                cmd[-1] = "0" * 64
            else:
                need(run.stdout.strip() == study_pin, "byte-identical joint curvature replay")
                proof = None
                cmd[-3] = "0" * 64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "incorrect pin refused")
            print(f"Gitless Hunter joint curvature {action} passed", file=sys.stderr, flush=True)
            return proof

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, audit = pool.map(verify_action, ("replay", "audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "source_files": len(files),
            "logical_bytes": size, "payload_bytes_copied": 0, "gitless": True, "temporary_export_removed": True,
            "denial_probes_per_process": 6, "files_sha256": {str(p.relative_to(OWNER)): h for p, h in files.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    proof = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(proof, sort_keys=True, indent=2))
