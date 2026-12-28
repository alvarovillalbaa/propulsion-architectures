"""Verify the frozen UIUC gain certificates in a confined source stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER / "successors/uiuc-rotation-compatibility-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze, result = STUDY / "freeze.json", STUDY / "results/study.json"
    ensure(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned UIUC rotation inputs")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name, pin in method["sources_sha256"].items()}
    paths.update({STUDY / name: pin for name, pin in method["files_sha256"].items()})
    here = Path(__file__).resolve()
    paths.update({p: digest(p) for p in (here, here.with_name("verify_blade_domain_export.py"),
                                        result.with_name("first-attempt.json"))})
    paths.update({freeze: freeze_pin, result: study_pin})
    size = sum(path.stat().st_size for path in paths)
    ensure(size < 2 * 1024**2, "bounded hardlinked input stage")
    entry = str((STUDY / "study.py").relative_to(OWNER))

    with TemporaryDirectory(prefix="ae03-uiuc-rotation-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, pin in paths.items():
            path = src.relative_to(OWNER)
            ensure(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "confined exact input")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            ensure(digest(dst) == pin, "matching staged bytes")
        ensure(not any(stage.rglob(".git")), "Gitless export")

        def action(name, freeze_arg=freeze_pin, study_arg=study_pin):
            command = [runtimes[name], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, name,
                       "--freeze-sha256", freeze_arg, "--study-sha256", study_arg]
            return subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=360)

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, raw = pool.map(action, ("replay", "audit"))
        ensure(replay.returncode == raw.returncode == 0, replay.stderr + raw.stderr)
        audit = json.loads(raw.stdout)
        ensure(audit["status"] == "PASS" and
               replay.stdout.strip() == audit["study_sha256"] == study_pin, "same exact rotation comparison")
        bad_freeze = action("replay", freeze_arg="0" * 64)
        bad_study = action("audit", study_arg="0" * 64)
        ensure(bad_freeze.returncode != 0 and "pinned UIUC rotation method" in bad_freeze.stderr
               and bad_study.returncode != 0 and "pinned UIUC rotation outcome" in bad_study.stderr,
               "incorrect pins refused")

        staged = stage / result.relative_to(OWNER)
        changed = json.loads(staged.read_bytes())
        changed["pairs"]["apce_10x5"]["outer_J"]["lower_certificate"]["cover"][0]["positive_gap"] = "0"
        staged.unlink()
        staged.write_text(json.dumps(changed), encoding="utf-8")
        changed_pin = digest(staged)
        false_gap = action("audit", study_arg=changed_pin)
        ensure(changed_pin != study_pin and false_gap.returncode != 0
               and "positive gap throughout each excluded gain cell" in false_gap.stderr,
               "false gain gap rejected even with a matching digest")
    ensure(not stage.exists() and all(digest(src) == pin for src, pin in paths.items()), "export removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "gitless": True, "source_files": len(paths), "logical_source_bytes": size,
            "temporary_export_removed": True, "denial_probes_per_process": 6,
            "negative_controls": {"wrong_freeze_and_study_pins": 2, "rehashed_false_gain_gap": 1},
            "files_sha256": {str(src.relative_to(OWNER)): pin for src, pin in paths.items()},
            "runtimes": {name: subprocess.check_output([p, "--version"], text=True).strip()
                         for name, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
