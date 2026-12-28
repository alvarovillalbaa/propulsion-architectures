"""Verify the shared two-mode shape with no Git metadata or network access."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_crossing_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER / "successors/hunter-joint-angle-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    result = STUDY / "results/study.json"
    first = result.with_name("first-attempt.json")
    ensure(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned Hunter joint-pitch inputs")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name, pin in method["source_sha256"].items()}
    paths.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    paths.update({freeze: freeze_pin, result: study_pin, first: digest(first)})
    here = Path(__file__).resolve()
    for path in (here, here.with_name("verify_blade_crossing_export.py")):
        paths[path] = digest(path)
    size = sum(path.stat().st_size for path in paths)
    ensure(size < 2 * 1024**2, "bounded hardlinked input stage")
    entry = str((STUDY / "run_joint_angle.py").relative_to(OWNER))
    with TemporaryDirectory(prefix="ae03-hunter-joint-pitch-verify-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, want in paths.items():
            path = src.relative_to(OWNER)
            ensure(src.resolve() == src and ".git" not in path.parts and digest(src) == want, "confined verified inputs")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            ensure(digest(dst) == want, "same staged source bytes")
        ensure(not any(stage.rglob(".git")), "Gitless source stage")

        def invoke(action, requested_freeze=freeze_pin, requested_study=study_pin):
            command = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                       "--freeze-sha256", requested_freeze, "--study-sha256", requested_study]
            return subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=300)

        def verify_action(action):
            good = invoke(action)
            ensure(good.returncode == 0, good.stderr)
            wrong = "0" * 64
            bad = invoke(action, requested_freeze=wrong) if action == "replay" else invoke(action, requested_study=wrong)
            ensure(bad.returncode != 0 and "pinned Hunter joint-pitch" in bad.stderr, "incorrect pin refused")
            return good.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
        staged = stage / result.relative_to(OWNER)
        changed = json.loads(staged.read_bytes())
        endpoint = changed["arms"]["printed_inner"]["stationary_endpoints"]["2/maximum"]
        endpoint["stationary_Hz_squared"] = "0"
        staged.unlink()
        staged.write_text(json.dumps(changed), encoding="utf-8")
        bad = invoke("audit", requested_study=digest(staged))
        ensure(bad.returncode != 0 and "stationary endpoint reads exact witness ordinate" in bad.stderr,
               "audit rejected a rehashed invalid endpoint")

    audit = json.loads(independent)
    ensure(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
           "byte-identical replay and independent exact audit")
    ensure(not stage.exists() and all(digest(src) == h for src, h in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "gitless": True, "source_files": len(paths), "logical_source_bytes": size,
            "payload_bytes_copied": 0, "temporary_export_removed": True, "denial_probes_per_process": 6,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "rehashed_invalid_endpoint_rejected": True,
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
