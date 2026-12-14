"""Check the frozen Hunter concavity study in a read-only source stage."""

import argparse
import json
import sys

import verify_hunter_twisted_export as export


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    export.STUDY = export.OWNER / "successors/hunter-first-mode-curvature-v1"
    report = export.verify(
        args.freeze_sha256, args.study_sha256,
        {"replay": args.replay_python, "audit": args.audit_python},
    )
    print(json.dumps(report, sort_keys=True, indent=2))
