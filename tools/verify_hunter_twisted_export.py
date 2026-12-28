"""Replay the archived propeller spectrum in a read-only Gitless tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_blade_domain_export import OWNER, WRAPPER, digest, ensure

STUDY = OWNER/"successors/hunter-twisted-blade-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY/"freeze.json"
    ensure(digest(freeze)==freeze_pin,"pinned benchmark freeze")
    method = json.loads(freeze.read_bytes())
    first = STUDY/"results/first-attempt.json"
    files = {OWNER/p:h for p,h in method["bound_owner_files_sha256"].items()}
    files.update({STUDY/p:h for p,h in method["files_sha256"].items()})
    files.update({freeze:freeze_pin,STUDY/"results/study.json":study_pin,first:digest(first)})
    for path, h in files.items():
        ensure(path.resolve()==path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
               and digest(path)==h,"confined checked input")
    size = sum(path.stat().st_size for path in files)
    ensure(size <= 1024**2,"bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae03-hunter-twisted-",dir="/private/tmp") as tmp:
        stage = Path(tmp)/OWNER.name
        for src, h in files.items():
            target = stage/src.relative_to(OWNER)
            target.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,target)
            ensure(digest(target)==h,"same staged input")
        ensure(not any(stage.rglob(".git")),"Gitless source stage")
        entry = str((STUDY/"run.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action],"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,action,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=300)
            ensure(got.returncode==0,got.stderr)
            if action=="audit":
                result=json.loads(got.stdout)
                ensure(result["status"]=="PASS" and result["study_sha256"]==study_pin,"independent mode audit")
                index=-1
            else:
                ensure(got.stdout.strip()==study_pin,"byte-identical mesh replay")
                result=None
                index=-3
            cmd[index]="0"*64
            bad=subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=20)
            ensure(bad.returncode!=0 and "pinned" in bad.stderr,"incorrect input pin refused")
            return result

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay,audit=pool.map(verify_action,("replay","audit"))
    ensure(replay is None and audit is not None and not stage.exists() and all(digest(p)==h for p,h in files.items()),
           "stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"byte_identical_replay":True,
            "independent_audit":audit,"wrong_pin_controls":{"replay":"freeze","audit":"study"},
            "source_files":len(files),"logical_source_bytes":size,"payload_bytes_copied":0,"gitless":True,
            "temporary_export_removed":True,"denial_probes_per_process":6,
            "files_sha256":{str(p.relative_to(OWNER)):h for p,h in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args=cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python}),sort_keys=True,indent=2))
