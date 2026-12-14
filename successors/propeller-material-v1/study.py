"""Recompute a bounded authored census without modifying retained outcomes."""

from collections import Counter
from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"src"))
from propeller_materials import VERSION, screen


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    protocol = json.loads((HERE/"protocol.json").read_text())
    if protocol["model_version"] != VERSION:
        raise ValueError("protocol/model version mismatch")
    base = json.loads((HERE/protocol["base_input"]).read_text())
    rows = []
    for material, thickness, rpm, thrust in itertools.product(
            protocol["material_cards"], protocol["grid"]["thickness_m"],
            protocol["grid"]["rpm"], protocol["grid"]["thrust_N"]):
        record = deepcopy(base)
        record["screen_id"] = f'{material["id"]}-h{thickness}-rpm{rpm}-T{thrust}'
        record["material"].update(material)
        record["geometry"]["thickness_m"] = thickness
        record["operation"].update(rpm=rpm, thrust_N=thrust,
                                   available_shaft_power_W=protocol["available_shaft_power_W"])
        rows.append({"input": record, "result": screen(record)})
    if len(rows) != protocol["scheduled_count"]:
        raise ValueError("scheduled denominator mismatch")
    files = [HERE/"protocol.json", HERE/protocol["base_input"], HERE/"study.py",
             *sorted((HERE/"src").glob("*.py")), *sorted((HERE/"tests").glob("*.py"))]
    return {"protocol_id": protocol["protocol_id"], "stage": protocol["stage"],
            "scheduled_count": len(rows), "attempted_count": len(rows),
            "status_counts": dict(sorted(Counter(r["result"]["status"] for r in rows).items())),
            "source_sha256": {str(p.relative_to(HERE)): sha(p) for p in files},
            "independent_measured_materials": 0, "physical_validation": False,
            "rows": rows}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("usage: study.py [--check]")
    result = run()
    if sys.argv[1:] == ["--check"]:
        if result != json.loads((HERE/"results/census.json").read_text()):
            raise SystemExit("retained census differs; use a successor rather than overwriting")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
