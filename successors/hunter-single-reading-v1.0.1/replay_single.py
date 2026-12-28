"""Reproduce the original Hunter method with exact rational serialization."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.with_name("hunter-single-reading-v1")
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(OLD))
import run_single as parent
from run_single import claim, digest, load, require


def rational(value):
    if isinstance(value,Fraction):
        return str(value)
    raise TypeError(f"Unsupported study value {type(value).__name__}")


def encode(value):
    return (json.dumps(value,default=rational,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def bind():
    deviation = load(HERE/"deviation.json")
    *inputs,method = parent.bind()
    require(load(OLD/"freeze.json")==method and digest(OLD/"freeze.json")==deviation["parent_freeze_sha256"]
            and digest(OLD/"results/first-attempt.json")==deviation["failed_attempt_marker_sha256"]
            and digest(OLD/"results/study.json")==deviation["failed_result_sha256"],"same frozen incomplete first capture")
    files = ("README.md","deviation.json","replay_single.py")
    freeze = {"study":deviation["study"],"parent_freeze_sha256":deviation["parent_freeze_sha256"],
              "files_sha256":{name:digest(HERE/name) for name in files}}
    return inputs,freeze


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs,method = bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh rational serialization study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE)==args.freeze_sha256 and load(FREEZE)==method,"pinned corrected single-reading method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        payload = encode(parent.build(*inputs,marker))
        with study.open("xb") as stream:
            stream.write(payload)
        print(digest(study))
        return
    require(load(first)==marker and digest(study)==args.study_sha256,"pinned corrected single-reading result")
    if args.action=="audit":
        from audit_single import audit
        sys.stdout.buffer.write(encode(audit(*inputs,load(study),marker) | {"study_sha256":args.study_sha256}))
    else:
        require(study.read_bytes()==encode(parent.build(*inputs,marker)),"byte-identical corrected single-reading replay")
        print(args.study_sha256)


if __name__=="__main__":
    main()
