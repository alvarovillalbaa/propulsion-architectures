"""Replay the Hunter zero-offset certificate in a bounded Gitless stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER/"successors/hunter-common-zero-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY/"freeze.json"
    ensure(digest(freeze) == freeze_pin,"pinned Hunter zero-offset method")
    method = json.loads(freeze.read_bytes())
    files = {OWNER / p:h for p,h in method["source_sha256"].items()}
    files.update({STUDY / n:h for n,h in method["files_sha256"].items()})
    first = STUDY/"results/first-attempt.json"
    files.update({freeze:freeze_pin,STUDY/"results/study.json":study_pin,first:digest(first)})
    here = Path(__file__).resolve()
    for p in (here,here.with_name("verify_blade_domain_export.py")):
        files[p] = digest(p)
    size = sum(path.stat().st_size for path in files)
    ensure(size < 8*1024**2,"bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae03-hunter-common-zero-",dir="/private/tmp") as tmp:
        stage = Path(tmp)/OWNER.name
        for src,pin in files.items():
            path = src.relative_to(OWNER)
            ensure(src.resolve() == src and ".git" not in path.parts and digest(src) == pin,"confined verified inputs")
            dest = stage/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dest)
            ensure(digest(dest) == pin,"same staged bytes")
        ensure(not any(stage.rglob(".git")),"Gitless source stage")
        entry = str((STUDY/"run_common_zero.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action],"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,action,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=120)
            ensure(got.returncode == 0,got.stderr)
            cmd[-3 if action == "replay" else -1] = "0" * 64
            bad = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=20)
            ensure(bad.returncode != 0 and "pinned Hunter zero-offset" in bad.stderr,"incorrect pin refused")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action,("replay","audit"))
    audit = json.loads(independent)
    ensure(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
           "byte-identical replay and independent exact calibration audit")
    ensure(not stage.exists() and all(digest(src) == pin for src,pin in files.items()),"stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"byte_identical_replay":True,
            "independent_audit":audit,"gitless":True,"source_files":len(files),"logical_source_bytes":size,
            "payload_bytes_copied":0,"temporary_export_removed":True,"denial_probes_per_process":6,
            "wrong_pin_controls":{"replay":"freeze","audit":"study"},"files_sha256":{
                str(src.relative_to(OWNER)):pin for src,pin in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    proof = verify(args.freeze_sha256,args.study_sha256,{"replay":args.replay_python,"audit":args.audit_python})
    print(json.dumps(proof,sort_keys=True,indent=2))
