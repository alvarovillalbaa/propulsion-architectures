"""Bind and run the rotation-only comparison of UIUC curve bands."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SOURCE = HERE.with_name("advancing-propeller-v1")
PAIRS = HERE.with_name("curve-compatibility-v1") / "inputs.json"
ACQUISITION = SOURCE / "results/acquisition.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(SOURCE))
from model import parse, rounding
sys.path.remove(str(SOURCE))

from curves import guaranteed_window, nominal_factor
from gain import optimize


def require(condition, label):
    if not condition:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encoded(data):
    return (json.dumps(data, sort_keys=True, default=str, separators=(",", ":"), allow_nan=False) + "\n").encode()


def claim(path, data):
    with path.open("xb") as file:
        file.write(encoded(data))


def bind():
    plan = read(HERE / "protocol.json")
    paths = dict(plan["source_sha256"])
    for key, pin in paths.items():
        src = OWNER / key
        require(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == pin, "pinned source references")
    selection = read(PAIRS)["pairs"]
    acquired = read(ACQUISITION)
    require(acquired["status"] == "PASS", "complete parent acquisition")
    raw = {}
    for item in acquired["rows"]:
        body = item["body"]
        path = SOURCE / body["path"]
        require(item["status"] == "ACQUIRED" and path.is_relative_to(SOURCE / "raw") and path.resolve() == path
                and path.stat().st_size == body["bytes"] and digest(path) == body["sha256"],
                "confined exact published table")
        raw[item["id"]] = path
        paths[str(path.relative_to(OWNER))] = body["sha256"]
    require(len(raw) == 6 and sorted(r for pair in selection for r in pair["runs"]) == sorted(raw),
            "same six tables and three pairs")
    names = ("README.md", "protocol.json", "curves.py", "gain.py", "study.py", "audit.py")
    method = {"study": plan["study"], "sources_sha256": paths, "files_sha256": {p: digest(HERE / p) for p in names}}
    return plan, selection, raw, method


def unpack(rows):
    values = list(zip(*(r["values"] for r in rows), strict=True))
    widths = list(zip(*(tuple((hi - lo) / 2 for lo, hi in map(rounding, r["lexemes"])) for r in rows), strict=True))
    return values[0], widths[0], {"CT": (values[1], widths[1]), "CP": (values[2], widths[2])}


def build(plan, selection, raw, marker):
    rows = {k: parse(path.read_bytes()) for k, path in raw.items()}
    require(sum(map(len, rows.values())) == plan["expected_numeric_rows"], "all signed source rows retained")
    gains = tuple(map(Q, plan["rotation_multiplier"]))
    require(0 < gains[0] < 1 < gains[1], "finite positive gain bracket")
    cases = {}
    for spec in selection:
        pair = [unpack(rows[k]) for k in spec["runs"]]
        window = guaranteed_window(*pair, gains)
        nominal = nominal_factor(*pair, window)
        fixed = optimize(pair, window, gains, nominal["factor"], False, plan)
        shifted = optimize(pair, window, gains, nominal["factor"], True, plan)
        cases[spec["id"]] = {"original_runs": spec["runs"], "fixed_window": window, "gain_one_printed": nominal,
                            "printed_J": fixed, "outer_J": shifted}
    return marker | {"runs": {k: len(v) for k, v in rows.items()}, "pairs": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, selection, raw, method = bind()
    if args.action == "seal":
        require(not STUDY.parent.exists(), "fresh UIUC compatibility study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and read(FREEZE) == method, "pinned UIUC rotation method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(plan, selection, raw, marker))
        print(digest(STUDY))
        return
    require(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned UIUC rotation outcome")
    if args.action == "replay":
        require(encoded(build(plan, selection, raw, marker)) == STUDY.read_bytes(), "byte-identical UIUC rotation replay")
        print(digest(STUDY))
    else:
        from audit import audit
        data = audit(plan, selection, raw, read(STUDY), marker)
        sys.stdout.buffer.write(encoded(data | {"study_sha256": digest(STUDY)}))


if __name__ == "__main__":
    main()
