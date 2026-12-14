"""File CLI for the exploratory power-only successor screen."""

import argparse
import json
from pathlib import Path
import sys

from . import screen


def main():
    parser = argparse.ArgumentParser(description="AE-03 continuous-ramp buffer power screen")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text())
        result = screen(data["mission"], data["card"], **data.get("options", {}))
        print(json.dumps(result, sort_keys=True, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
