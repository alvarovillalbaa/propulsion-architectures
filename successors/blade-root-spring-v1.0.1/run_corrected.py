"""Normalize inherited rpm keys and replay the pinned root-spring method."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("blade-root-spring-v1")
MARKER = HERE / "results/first-attempt.json"
RESULT = HERE / "results/study.json"
METHOD = ("README.md", "protocol.json", "run_corrected.py", "tests/test_corrected.py")
sys.path.insert(0,str(PRIOR))
from run_root import solve, source, claim, digest, encode, need, read, marker, pinned as prior_pinned
from audit_root import audit
sys.path.pop(0)


def numeric_points(steady):
    return steady | {"points":[r | {"rpm":list(map(Q,r["rpm"]))} for r in steady["points"]]}


def bind(plan):
    original = read(PRIOR/"protocol.json")
    pin = plan["predecessor_freeze_sha256"]
    prior_pinned(original,pin)
    start=PRIOR/"results/first-attempt.json"
    failure=PRIOR/"results/failure.json"
    need(digest(start)==plan["predecessor_first_attempt_sha256"] and
         start.read_bytes()==encode(marker(pin)) and digest(failure)==plan["predecessor_failure_sha256"] and
         not (PRIOR/"results/study.json").exists(),"preserved failed first capture")
    old=read(failure)
    need(old["scientific_report_written"] is False and old["error"]=="KeyError: 0" and
         old["successor"]==plan["study"],"same point-key correction")
    return original | {"study":plan["study"]}


def freeze_record(plan):
    return {"study":plan["study"],"before_corrected_capture":True,
            "files_sha256":{p:digest(HERE/p) for p in METHOD}}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("freeze","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args=cli.parse_args()
    plan=read(HERE/"protocol.json")
    study=bind(plan)
    if args.action=="freeze":
        need(not MARKER.exists() and not RESULT.exists(),"corrected version already used")
        claim(HERE/"freeze.json",freeze_record(plan))
        print(digest(HERE/"freeze.json"))
        return
    pin=args.freeze_sha256
    need(digest(HERE/"freeze.json")==pin and read(HERE/"freeze.json")==freeze_record(plan),
         "frozen root spring correction")
    geometry,models,spin,steady=source(study)
    bound=geometry,models,spin,numeric_points(steady)
    if args.action=="capture":
        MARKER.parent.mkdir(exist_ok=True)
        claim(MARKER,marker(pin))
        claim(RESULT,solve(study,pin,bound))
    else:
        need(MARKER.read_bytes()==encode(marker(pin)),"exclusive corrected capture")
        if args.action=="audit":
            need(digest(RESULT)==args.study_sha256,"corrected study pin")
            checked=audit(study,pin,read(RESULT),bound)
            print(encode(checked|{"study_sha256":args.study_sha256}).decode(),end="")
            return
        need(RESULT.read_bytes()==encode(solve(study,pin,bound)),"byte-exact corrected study")
    print(digest(RESULT))


if __name__=="__main__":
    main()
