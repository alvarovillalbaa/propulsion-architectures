"""Mass feedback on AE-03 profiles, shared by two separate successor protocols."""

from collections import Counter
from copy import deepcopy
from decimal import Decimal
from itertools import product
from math import isclose
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(sys.argv[0]).resolve().parent
REPO = HERE.parents[1]
PLAN = json.loads((HERE / "protocol.json").read_bytes())
INPUTS = [Path(__file__).resolve(), HERE / "protocol.json"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


sys.path.insert(0, str(REPO / "src"))
from propulsion_architectures.model import evaluate

INPUTS.extend([HERE / "run.py", REPO / "src/propulsion_architectures/model.py",
               REPO / "src/propulsion_architectures/__init__.py"])
SAF = HERE.parent / "saf-comparators.json"
require(digest(SAF) == PLAN["saf_input_sha256"], "unexpected AE-09 artifact")
INPUTS.append(SAF)
COMPARATORS = json.loads(SAF.read_bytes())["cards"]


def read_files(folder, names):
    files = {key: REPO / folder / (key + ".json") for key in names}
    INPUTS.extend(files.values())
    return {name: json.loads(path.read_bytes()) for name, path in files.items()}


CARDS = read_files("component_cards", ["conventional", "saf"] + PLAN["chains"])
MISSIONS = read_files("reference_missions", PLAN["main"]["families"])


def variants(pilot):
    yield "kerosene", CARDS["conventional"], {}
    for name, mix in COMPARATORS.items():
        card = deepcopy(CARDS["conventional"])
        card.update(chain="saf", id=name)
        card["carrier"].update(energy_J_kg=mix["LHV_J_kg"], density_kg_m3=mix["density_kg_m3"])
        yield name, card, {}
    if PLAN["study"] == "AE-03-E":
        levels = [250, 500] if pilot else PLAN["carrier_Wh_kg"]
        for energy, factor in product(levels, PLAN["drive_power_factors"]):
            card = deepcopy(CARDS["battery"])
            card["carrier"]["energy_J_kg"] = energy * 3600
            for part in ("inverter", "motor"):
                card["components"][part]["W_kg"] *= factor
            yield f"{energy}Wh-{factor}x", card, {}
    else:
        for chain, (variant, settings) in product(PLAN["chains"], PLAN["variants"].items()):
            if pilot and variant not in ("nominal", "more_space"):
                continue
            card = deepcopy(CARDS[chain])
            for key, value in settings.items():
                if key in card["carrier"]:
                    card["carrier"][key] = value
            card["components"]["converter"]["W_kg"] *= settings.get("converter_factor", 1)
            card["thermal"]["rejection_W_kg"] *= settings.get("cooling_factor", 1)
            yield chain + "/" + variant, card, settings


def check_ledger(result):
    e = {k: Decimal(str(v)) for k, v in result["energy"].items()}
    src = e["carrier_withdrawn_J"] + e["buffer_withdrawn_J"]
    sinks = sum(e[k] for k in ("shaft_J", "storage_lost_J", "exhaust_J",
                               "rejected_J", "thermal_change_J"))
    mass = sum(Decimal(str(v)) for v in result["mass_ledger_kg"].values())
    require(abs(mass / Decimal(str(result["installed_mass_kg"])) - 1) <= Decimal("1e-10"),
            "mass sum")
    require(abs(sinks / src - 1) <= Decimal("1e-10") and e["reserve_shaft_J"] > 0,
            "energy or reserve")


def solve(mission, fixed, ref, name, card, settings):
    task = deepcopy(mission)
    task["system_volume_limit_m3"] *= settings.get("volume_limit_factor", 1)
    base = evaluate(task, card, step_s=10)
    coarse = evaluate(task, card, step_s=30)
    for result in (coarse, base):
        check_ledger(result)
    error = abs(coarse["gross_source_J"] / base["gross_source_J"] - 1)
    require(error <= .01, "temporal refinement")
    m0 = base["installed_mass_kg"]
    row = dict(name=name, prescribed_status=base["status"], prescribed_kg=round(m0, 4),
               refinement_error=round(error, 10), status="unsupported")
    if m0 >= ref:
        return row | {"constraints": ["no_positive_mass_solution"]}
    # All demand and ratings scale together, leaving relative load unchanged.
    z = 1.0
    for iterations in range(1, 257):
        updated = (fixed + z * m0) / ref
        if abs(updated / z - 1) < 1e-10:
            z = updated
            break
        z = updated
    else:
        return row | {"constraints": ["iteration_limit"]}
    require(isclose(z, fixed / (ref - m0), rel_tol=1e-8), "analytic solution")
    for segment in task["segments"]:
        segment["shaft_W"] = [p * z for p in segment["shaft_W"]]
    scaled = evaluate(task, card, step_s=10)
    row.update(status=scaled["status"], constraints=scaled["constraints"],
               iterations=iterations, power_scale=round(z, 8))
    if scaled["status"] == "unsupported":
        return row
    check_ledger(scaled)
    require(isclose(fixed + scaled["installed_mass_kg"], ref * z, rel_tol=1e-8),
            "departure mass balance")
    require(isclose(scaled["gross_source_J"], base["gross_source_J"] * z, rel_tol=1e-8),
            "independently evaluated demand")
    basis = PLAN["prices_2026_12_13_scenario"]
    e = scaled["energy"]
    eur = e["buffer_withdrawn_J"] / 3.6e6 * basis["stored_electric_EUR_kWh"]
    if card["chain"] == "battery":
        eur += e["carrier_withdrawn_J"] / 3.6e6 * basis["stored_electric_EUR_kWh"]
    else:
        price = (COMPARATORS[name]["EUR_kg"] if name in COMPARATORS else
                 basis["kerosene_EUR_kg"] if name == "kerosene" else basis["hydrogen_EUR_kg"])
        eur += e["carrier_withdrawn_J"] / card["carrier"]["energy_J_kg"] * price
    return row | dict(installed_kg=round(scaled["installed_mass_kg"], 4),
                      installed_m3=round(scaled["installed_volume_m3"], 5),
                      ledger_kg={k: round(v, 4) for k, v in scaled["mass_ledger_kg"].items()},
                      shaft_MJ=round(e["shaft_J"] / 1e6, 4), supply_MJ=round(scaled["gross_source_J"] / 1e6, 4),
                      reserve_MJ=round(e["reserve_source_J"] / 1e6, 4),
                      waste_MJ=round(e["heat_J"] / 1e6, 4),
                      coolant_peak_K=round(scaled["maximum_coolant_K"], 3),
                      expense_EUR=round(eur, 3))


def compare(block):
    def passes(label):
        return block[label]["status"] == "conditional"

    if PLAN["study"] == "AE-03-E":
        first = {}
        for factor in PLAN["drive_power_factors"]:
            first[str(factor)] = next((e for e in PLAN["carrier_Wh_kg"]
                                       if f"{e}Wh-{factor}x" in block and passes(f"{e}Wh-{factor}x")), None)
        return {"first_Wh_kg": first,
                "nominal_failure": int(not passes("250Wh-1x")),
                "energy_recovery": int(not passes("250Wh-1x") and passes("500Wh-1x")),
                "drive_recovery": int(not passes("250Wh-1x") and passes("250Wh-2x"))}
    scores = {}
    for chain in PLAN["chains"]:
        keys = [name for name in block if name.startswith(chain + "/")]
        nominal = block[chain + "/nominal"]
        scores[chain + "/eligible"] = int(nominal["status"] == "infeasible")
        for key in keys:
            scores[key] = int(nominal["status"] == "infeasible" and passes(key))
    return scores


def campaign(pilot):
    factors = PLAN["pilot" if pilot else "main"]
    cells = []
    effects = Counter()
    statuses = Counter()
    for family, scale, dt in product(factors["families"], factors["cruise_scales"],
                                     factors["temperature_offsets_K"]):
        m = deepcopy(MISSIONS[family])
        m["range_m"] *= scale
        m["segments"][2]["duration_s"] *= scale
        for segment in m["segments"]:
            segment["temperature_K"] += dt
        fixed = PLAN["airframe_excluding_payload_and_system_kg"][family] + m["payload_kg"]
        ref = fixed + evaluate(m, CARDS["conventional"], step_s=10)["installed_mass_kg"]
        block = {label: solve(m, fixed, ref, label, card, setting)
                 for label, card, setting in variants(pilot)}
        require(block["kerosene"]["power_scale"] == 1, "baseline mass anchoring")
        require(len(block) == (8 if pilot else 16 if PLAN["study"] == "AE-03-E" else 20), "arms")
        contrast = compare(block)
        effects.update({k: v for k, v in contrast.items() if isinstance(v, int)})
        statuses.update(r["status"] for r in block.values())
        cells.append(dict(family=family, km=m["range_m"] / 1000, offset_K=dt, results=block,
                          contrast=contrast))
    require(len(cells) == (1 if pilot else 12), "mission count")
    return {"summary": {"status_all_arms": dict(statuses), "paired": dict(effects),
                        "scheduled": sum(statuses.values()), "missions": len(cells)},
            "missions": cells}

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
    path = HERE / "result.json"
    payload = encode(data)
    if args.capture:
        with path.open("xb") as file:
            file.write(payload)
    require(path.read_bytes() == payload, "replay differs from first capture")
    print(json.dumps(data["main"]["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
