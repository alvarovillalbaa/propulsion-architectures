"""Verify the blade reading budget in a bounded Gitless source tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER/"successors/blade-reading-budget-v1"
RECEIPT = OWNER/"docs/results/2026/12-02/blade-speed-mismatch-verification.json"


def verify(freeze_pin,study_pin,runtimes):
    freeze = STUDY/"freeze.json"
    ensure(digest(freeze)==freeze_pin,"pinned reading budget method")
    method = json.loads(freeze.read_bytes())
    pin = method["mismatch_receipt_sha256"]
    ensure(digest(RECEIPT)==pin,"pinned speed-mismatch receipt")
    files = {OWNER/p:h for p,h in json.loads(RECEIPT.read_bytes())["files_sha256"].items()}
    first = STUDY/"results/first-attempt.json"
    tool = Path(__file__).resolve()
    files.update({RECEIPT:pin,freeze:freeze_pin,STUDY/"results/study.json":study_pin,
                  first:digest(first),tool:digest(tool)})
    files.update({STUDY/n:h for n,h in method["files_sha256"].items()})
    for path,expected in files.items():
        ensure(path.resolve()==path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
               and digest(path)==expected,"confined checked input")
    size = sum(path.stat().st_size for path in files)
    ensure(size<=20*1024**2,"bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae03-reading-budget-",dir="/private/tmp") as tmp:
        stage = Path(tmp)/OWNER.name
        for src,expected in files.items():
            dst = stage/src.relative_to(OWNER)
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dst)
            ensure(digest(dst)==expected,"pinned staged payload")
        ensure(not any(stage.rglob(".git")),"no Git metadata")
        entry = str((STUDY/"run_reading.py").relative_to(OWNER))

        def verify_action(action,runtime):
            cmd = [runtime,"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,action,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=900)
            ensure(got.returncode==0,got.stderr)
            if action=="audit":
                independent=json.loads(got.stdout)
                ensure(independent["status"]=="PASS" and independent["study_sha256"]==study_pin,
                       "same independent proof")
                index,kind = -1,"study"
            else:
                ensure(got.stdout.strip()==study_pin,"byte-identical reading budget replay")
                independent = None
                index,kind = -3,"freeze"
            cmd[index] = "0"*64
            bad = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=30)
            ensure(bad.returncode!=0 and "pinned" in bad.stderr,"incorrect pin refused")
            return action,independent,f"wrong {kind} pin rejected"

        audit,controls = None,{}
        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = [pool.submit(verify_action,action,runtime) for action,runtime in runtimes.items()]
            for task in as_completed(tasks):
                action,independent,refusal = task.result()
                if independent is not None:
                    audit = independent
                controls[action] = refusal
                print(f"Gitless blade reading budget {action} passed",file=sys.stderr,flush=True)
    ensure(audit is not None and not stage.exists() and all(digest(src)==h for src,h in files.items()),
           "removed stage and retained inputs")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"exact_replay":True,
            "independent_audit":audit,"wrong_pin_controls":controls,"source_files":len(files),"logical_bytes":size,
            "payload_bytes_copied":0,"gitless":True,"temporary_export_removed":True,"denial_probes_per_process":6,
            "files_sha256":{str(p.relative_to(OWNER)):h for p,h in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python}),sort_keys=True,indent=2))
