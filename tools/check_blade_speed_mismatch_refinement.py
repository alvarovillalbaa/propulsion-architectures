"""Verify a finer speed-mismatch bracket after the frozen first capture."""

import argparse
import json
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parents[1] / "successors/blade-speed-mismatch-v1"
sys.path.insert(0,str(STUDY))

from run_mismatch import bind, digest, encode, evaluate, need, read
from audit_mismatch import audit


def refine(study_pin):
    source = STUDY / "results/study.json"
    need(digest(source)==study_pin, "pinned first mismatch result")
    plan,bound,roles,previous,freeze = bind()
    freeze_path = STUDY / "freeze.json"
    initial = read(source)
    freeze_pin = digest(freeze_path)
    need(read(freeze_path)==freeze and initial["freeze_sha256"]==freeze_pin,
         "same frozen mechanical models and measurement assumptions")
    marker = {"study":plan["study"],"freeze_sha256":freeze_pin,"first_study_sha256":study_pin,
              "phase":"post_capture_millirpm_refinement"}
    finer = plan | {"target_bracket_units":1,"maximum_queries":24}
    value = evaluate(finer,bound,roles,previous,marker)
    for row,old in zip(value["roles"],initial["roles"],strict=True):
        for mode,branch in row["arms"].items():
            earlier = old["arms"][mode]
            need(earlier["status"]==branch["status"]=="bracketed"
                 and earlier["attainable_units"]<=branch["attainable_units"]
                 <=branch["excluded_units"]<=earlier["excluded_units"], "nested speed tolerance brackets")
    checked = audit(finer,bound,roles,previous,json.loads(encode(value)),marker)
    return value | {"independent_audit":checked}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--study-sha256",required=True)
    sys.stdout.buffer.write(encode(refine(cli.parse_args().study_sha256)))
