"""Find carrier-energy floors between the published grid points."""

from copy import deepcopy
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLAN = json.loads((HERE / "threshold-protocol.json").read_bytes())
INPUTS = [Path(__file__).resolve(), HERE / "threshold-protocol.json"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()



sys.path.insert(0, str(HERE.parent))
import matched_missions as native

PARENT = HERE / "result.json"
INPUTS.append(PARENT)
INPUTS.extend(native.INPUTS)
require(digest(PARENT) == PLAN["source_sha256"], "parent result binding")
ARCHIVE = json.loads(PARENT.read_bytes())
for name, original in ARCHIVE["inputs_sha256"].items():
    require(digest(REPO / name) == original, "parent changed")


def boundary(mission, factor):
    fixed = (native.PLAN["airframe_excluding_payload_and_system_kg"][mission["family"]]
             + mission["payload_kg"])
    ref = fixed + native.evaluate(mission, native.CARDS["conventional"], step_s=10)["installed_mass_kg"]
    card = deepcopy(native.CARDS["battery"])
    if factor:
        for part in ("motor", "inverter"):
            card["components"][part]["W_kg"] *= factor
    base = native.evaluate(mission, card, step_s=10)
    require(set(base["constraints"]) <= {"installed_mass", "installed_volume"}, "unexpected constraint")

    def split(ledger):
        # The variable term scales as 1 / (carrier Wh/kg).
        store = ledger["energy_carrier"] + ledger["containment_insulation"]
        other = sum(ledger.values()) - store
        if not factor:
            other -= ledger["motor"] + ledger["inverter"]
        return other, store * card["carrier"]["energy_J_kg"] / 3600

    m, c = split(base["mass_ledger_kg"])
    v, w = split(base["volume_ledger_m3"])
    mass_limit = mission["system_mass_limit_kg"]
    volume_limit = mission["system_volume_limit_m3"]
    power = max(max(s["shaft_W"]) for s in mission["segments"])
    denominators = (mass_limit * ref / (fixed + mass_limit) - m,
                    volume_limit * (ref - m) - fixed * v,
                    ref - m - fixed * power / card["ratings"]["maximum_W"])
    require(min(denominators) > 0, "positive available allowance")
    limits = {"mass": c / denominators[0], "volume": (fixed * w + volume_limit * c) / denominators[1],
              "map": c / denominators[2]}
    floor = max(limits.values())
    if factor:
        for step in (-.001, .001):
            card["carrier"]["energy_J_kg"] = (floor + step) * 3600
            direct = native.solve(mission, fixed, ref, "boundary", card, {})
            require((direct["status"] == "conditional") == (step > 0), "direct bracket")
    cell = card["carrier"]
    usable = floor * cell["usable_fraction"] * (1 - cell["degradation_fraction"]) / (1 + cell["tank_kg_per_kg"])
    return {"factor": factor if factor else "massless_limit",
            "limits_Wh_kg": {k: round(v, 4) for k, v in limits.items()},
            "active": max(limits, key=limits.get), "carrier_Wh_kg": round(floor, 4),
            "usable_pack_Wh_kg": round(usable, 4)}


def campaign(pilot):
    rows = []
    for case in ARCHIVE["main"]["missions"]:
        if case["offset_K"] != 0 or (case["km"] == 100) != pilot:
            continue
        mission = deepcopy(native.MISSIONS[case["family"]])
        mission["segments"][2]["duration_s"] *= case["km"] * 1000 / mission["range_m"]
        mission["range_m"] = case["km"] * 1000
        bounds = [boundary(mission, f) for f in (1, 2, 0)]
        a, b, c = [row["carrier_Wh_kg"] for row in bounds]
        require(a > b > c, "sensitivity order")
        rows.append({"km": case["km"], "family": case["family"], "bounds": bounds,
                     "floor_reduction_pct": round(100 * (1 - b / a), 4)})
    require(len(rows) == (1 if pilot else 5), "all reference distances")
    return {"summary": {"routes": len(rows),
                        "over_5pct": sum(r["floor_reduction_pct"] > 5 for r in rows)}, "rows": rows}

def main():
    parser = argparse.ArgumentParser(description=PLAN["hypothesis"])
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("pilot", "capture", "verify"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    bindings = {str(f.relative_to(REPO)): digest(f) for f in INPUTS}
    data = {"study": PLAN["study"], "version": PLAN["version"], "inputs_sha256": bindings,
            "evidence": PLAN["evidence"], "pilot": campaign(True)}
    if args.pilot:
        print(json.dumps(data["pilot"]["summary"], sort_keys=True))
        return
    data["main"] = campaign(False)
    require(bindings == {str(f.relative_to(REPO)): digest(f) for f in INPUTS}, "inputs changed")
    path = HERE / "threshold-result.json"
    payload = encode(data)
    if args.capture:
        with path.open("xb") as file:
            file.write(payload)
    require(path.read_bytes() == payload, "replay differs from first capture")
    print(json.dumps(data["main"]["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
