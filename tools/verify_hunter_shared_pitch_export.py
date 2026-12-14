"""Verify the shared-pitch calculation and its active-chord closure."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

FIRST = OWNER / "successors/hunter-shared-pitch-v1"
CLOSURE = OWNER / "successors/hunter-shared-pitch-v1.1"
RECEIPT = OWNER / "docs/results/2026/12-03/hunter-joint-speed-window-verification.json"


def verify(pins, runtimes):
    p0, p1 = pins
    files = {}
    entries = []
    for folder, script, (freeze_pin, study_pin) in (
        (FIRST, "run_shared_pitch.py", p0), (CLOSURE, "run_chord.py", p1)
    ):
        freeze = folder / "freeze.json"
        ensure(digest(freeze) == freeze_pin, "pinned shared-pitch freeze")
        method = json.loads(freeze.read_bytes())
        first = folder / "results/first-attempt.json"
        files.update({folder / n: h for n,h in method["files_sha256"].items()})
        files.update({freeze: freeze_pin, folder / "results/study.json": study_pin, first: digest(first)})
        entries.append(str((folder / script).relative_to(OWNER)))
    old = json.loads((FIRST / "freeze.json").read_bytes())
    pin = old["speed_window_receipt_sha256"]
    ensure(digest(RECEIPT) == pin, "pinned speed-window archive")
    for path, h in json.loads(RECEIPT.read_bytes())["files_sha256"].items():
        files[OWNER / path] = h
    files[RECEIPT] = pin
    for path in (Path(__file__).resolve(), Path(__file__).with_name("verify_blade_domain_export.py").resolve()):
        files[path] = digest(path)
    for path, h in files.items():
        ensure(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
               and digest(path) == h, "confined verified inputs")
    size = sum(path.stat().st_size for path in files)
    ensure(size < 2*1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae03-hunter-shared-pitch-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in files.items():
            path = stage / src.relative_to(OWNER)
            path.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, path)
            ensure(digest(path) == expected, "identical source bytes")
        ensure(not any(stage.rglob(".git")), "Gitless source stage")

        def verify_action(action):
            reports = {}
            for entry, (freeze_pin, study_pin) in zip(entries, pins, strict=True):
                command = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                           "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
                got = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=180)
                ensure(got.returncode == 0, got.stderr)
                command[-3 if action == "replay" else -1] = "0"*64
                bad = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=30)
                ensure(bad.returncode != 0 and "pinned" in bad.stderr, "incorrect pin rejected")
                reports[study_pin] = got.stdout.strip()
            return reports

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
    audits = []
    for freeze_pin, study_pin in pins:
        audit = json.loads(independent[study_pin])
        ensure(replay[study_pin] == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
               "byte-identical replay and independent exact audit")
        audits.append({"freeze_sha256": freeze_pin, **audit})
    ensure(not stage.exists() and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "byte_identical_replays": 2, "independent_audits": audits, "gitless": True,
            "wrong_pin_controls_per_study": {"replay": "freeze", "audit": "study"}, "denial_probes_per_process": 6,
            "source_files": len(files), "logical_source_bytes": size, "payload_bytes_copied": 0,
            "temporary_export_removed": True, "files_sha256": {str(src.relative_to(OWNER)): h for src, h in files.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--closure-freeze-sha256", required=True)
    cli.add_argument("--closure-study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    report = verify(((args.freeze_sha256, args.study_sha256), (args.closure_freeze_sha256, args.closure_study_sha256)),
                    {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(report, sort_keys=True, indent=2))
