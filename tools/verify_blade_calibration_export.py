"""Verify clock calibration in a bounded read-only source tree."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = Path("successors/blade-clock-calibration-v1")
RECEIPT = Path("docs/results/2026/12-02/blade-resolved-reversal-verification.json")


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    ensure(digest(OWNER / freeze) == freeze_pin, "pinned clock calibration method")
    method = json.loads((OWNER / freeze).read_bytes())
    pin = method["resolved_receipt_sha256"]
    ensure(digest(OWNER / RECEIPT) == pin, "pinned additive-resolution receipt")
    files = {Path(p):h for p,h in json.loads((OWNER / RECEIPT).read_bytes())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files.update({RECEIPT:pin, freeze:freeze_pin, STUDY / "results/study.json":study_pin,
                  first:digest(OWNER / first), tool.relative_to(OWNER):digest(tool)})
    files.update({STUDY / n:h for n,h in method["files_sha256"].items()})
    for path,expected in files.items():
        src = OWNER / path
        ensure(src.resolve() == src and src.is_relative_to(OWNER) and ".git" not in path.parts
               and digest(src) == expected, "confined verified source")
    size = sum((OWNER / p).stat().st_size for p in files)
    ensure(size <= 20 * 1024**2, "bounded hardlinked input stage")

    independent, controls = None, {}
    with TemporaryDirectory(prefix="ae03-calibration-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for path,expected in files.items():
            dst = stage / path
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(OWNER / path,dst)
            ensure(digest(dst) == expected, "same staged source bytes")
        ensure(not (stage / ".git").exists(), "no Git metadata")
        entry = str(STUDY / "run_calibration.py")
        for action,runtime in runtimes.items():
            cmd = [runtime,"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,action,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=900)
            ensure(got.returncode == 0,got.stderr)
            if action == "audit":
                independent = json.loads(got.stdout)
                ensure(independent["status"] == "PASS" and independent["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0"*64
                controls[action] = "wrong study pin rejected"
            else:
                ensure(got.stdout.strip() == study_pin, "byte-identical calibration replay")
                cmd[-3] = "0"*64
                controls[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=30)
            ensure(bad.returncode != 0 and "pinned" in bad.stderr,"wrong pin unexpectedly admitted")
            print(f"Gitless blade calibration {action} passed",file=sys.stderr,flush=True)
    ensure(not Path(tmp).exists() and all(digest(OWNER / p) == h for p,h in files.items()),
           "stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"exact_replay":True,
            "independent_audit":independent,"wrong_pin_controls":controls,"source_files":len(files),"logical_bytes":size,
            "payload_bytes_copied":0,"gitless":True,"temporary_export_removed":True,"denial_probes_per_process":6,
            "files_sha256":{str(p):h for p,h in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python}),sort_keys=True,indent=2))
