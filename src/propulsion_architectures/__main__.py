import argparse
import json
import sys
from pathlib import Path
from .model import evaluate, optimize_buffer


def main():
    p = argparse.ArgumentParser(description="AE-03 offline shaft-demand sensitivity model")
    p.add_argument("command", choices=("evaluate", "optimize-buffer"))
    p.add_argument("input", type=Path)
    args = p.parse_args()
    try:
        data = json.loads(args.input.read_text())
        function = evaluate if args.command == "evaluate" else optimize_buffer
        output = function(data["mission"], data["card"], **data.get("options", {}))
        print(json.dumps(output, sort_keys=True, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
