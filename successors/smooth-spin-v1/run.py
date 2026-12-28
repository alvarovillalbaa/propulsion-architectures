"""Freeze, capture and exactly replay the smooth-spin study."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name("periodic-spin-v1")
BEAM = HERE.with_name("centrifugal-stiffening-v1")
FROZEN = ("README.md", "protocol.json", "ramps.py", "run.py", "crosscheck.py", "tests/test_ramps.py")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def bind(plan):
    require(digest(PARENT/"freeze.json") == plan["periodic_freeze_sha256"], "parent freeze digest")
    require(digest(PARENT/"results/study.json") == plan["periodic_study_sha256"], "parent study digest")
    require(digest(BEAM/"card.json") == plan["card_sha256"], "blade card digest")
    manifest = read(PARENT/"freeze.json")["files_sha256"]
    for name in ("protocol.json", "beam.py", "intervals.py", "audit.py", "study.py"):
        require(digest(PARENT/name) == manifest[name], f"parent frozen dependency {name}")
    parent_plan = read(PARENT/"protocol.json")
    require(parent_plan["source_card_sha256"] == plan["card_sha256"] and
            digest(BEAM/"freeze.json") == parent_plan["source_freeze_sha256"] and
            digest(BEAM/"protocol.json") == read(BEAM/"freeze.json")["files"]["protocol.json"],
            "same frozen straight-blade lineage")
    return parent_plan, read(PARENT/"results/study.json"), read(BEAM/"card.json")


def select(plan, parent, baseline):
    low, high = plan["rpm"]
    rows = {(r["dimension"], r["low_dwell"], r["high_dwell"]): r
            for r in baseline["rows"] if [r["low_rpm"], r["high_rpm"]] == [low, high]
            and r["damping"] == plan["damping"]}
    roster = set(product(plan["dimensions"], parent["low_speed_and_dwells"][str(low)],
                         parent["high_speed_dwells"]))
    require(rows.keys() == roster and len(rows) == 27, "all matched zero-ramp controls")
    return rows


def plateau_times(low, high, ramp, design):
    if design == "hold_period":
        low, high = low - ramp, high - ramp
    else:
        require(design == "hold_plateaus", "registered schedule")
    require(min(low, high) >= 0, "nonnegative plateau duration")
    return low, high


def balance(matrix, factor):
    half = len(matrix)//2
    scales = [1]*half + [factor]*half
    return [[v * scales[j] / scales[i] for j, v in enumerate(row)] for i, row in enumerate(matrix)]


def summarize(rows):
    summary = {}
    for row in rows:
        by_design = summary.setdefault(row["schedule"], {})
        by_span = by_design.setdefault(row["ramp_dwell"], {})
        counts = by_span.setdefault(row["dimension"], Counter())
        label = row["classification"]
        counts[label] += 1
        counts[f'{row["zero_ramp"]}_to_{label}'] += 1

    primary_rows = [r for r in rows if r["schedule"] == "hold_period" and r["ramp_dwell"] == "1/16"]
    growth_by_dwell = Counter((r["low_dwell"], r["high_dwell"])
                              for r in primary_rows if r["classification"] == "real_growth")
    primary = {
        "three_term_counts": Counter(r["classification"] for r in primary_rows if r["dimension"] == 3),
        "three_term_parent_growth_retained": sum(r["dimension"] == 3 and
            r["classification"] == r["zero_ramp"] == "real_growth" for r in primary_rows),
        "all_three_basis_dimensions_grow": sum(x == 3 for x in growth_by_dwell.values()),
    }
    return summary, primary


def analyze(plan, parent_plan, baseline, blade, pin):
    # Import only after bind has verified the frozen predecessor files.
    sys.path.insert(0, str(PARENT))
    from beam import properties, state_matrix
    from intervals import characteristic, classify, exponential, multiply
    from ramps import transition

    eta, omega_ref2 = properties(blade)
    alpha = Fraction(plan["damping"])
    pi = Fraction(parent_plan["pi_decimal"])
    low_rpm, high_rpm = plan["rpm"]

    @cache
    def state(dim, rpm):
        return state_matrix(dim, eta, (pi*rpm/30)**2/omega_ref2, alpha)

    @cache
    def dwell(dim, rpm, time, balanced=True):
        a = state(dim, rpm)
        if balanced:
            a = balance(a, plan["basis_velocity_balance"])
        return exponential(a, time, parent_plan["arithmetic"]["taylor_order"])

    @cache
    def ramp(dim, time, lo, hi):
        k = plan["basis_velocity_balance"]
        return transition(balance(state(dim, lo), k), balance(state(dim, hi), k), time,
                          plan["taylor_order"], plan["cauchy_radius"], plan["maximum_integral_norm"])

    controls, rows = [], []
    for (dim, low, high), old in select(plan, parent_plan, baseline).items():
        low_q, high_q = Fraction(low), Fraction(high)
        step_map = multiply(dwell(dim, high_rpm, high_q, False), dwell(dim, low_rpm, low_q, False))
        coeffs = characteristic(step_map)
        require(json.loads(json.dumps(coeffs)) == old["characteristic_coefficients_dyadic"] and
                classify(coeffs)["classification"] == old["classification"], "parent zero-ramp coefficient parity")
        role = {"dimension": dim, "low_dwell": low, "high_dwell": high}
        controls.append({**role, "classification": old["classification"]})
        for text, design in product(plan["ramps"], plan["schedules"]):
            time = Fraction(text)
            tl, th = plateau_times(low_q, high_q, time, design)
            up, up_steps = ramp(dim, time, low_rpm, high_rpm)
            down, down_steps = ramp(dim, time, high_rpm, low_rpm)
            period_map = multiply(down, multiply(dwell(dim, high_rpm, th), multiply(up, dwell(dim, low_rpm, tl))))
            coeffs = characteristic(period_map)
            rows.append({**role, "ramp_dwell": text, "schedule": design, "period": str(tl+th+2*time),
                         "plateaus": [str(tl), str(th)], "ramp_segments": [up_steps, down_steps],
                         "zero_ramp": old["classification"], "characteristic_coefficients_dyadic": coeffs,
                         **classify(coeffs)})
    require(len(rows) == 216, "complete smooth-spin grid")
    summary, primary = summarize(rows)
    return {"version": plan["version"], "freeze_sha256": pin, "controls": controls,
            "rows": rows, "summary": summary, "primary": primary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE/"protocol.json")
    parent, baseline, blade = bind(plan)
    freeze = HERE/"freeze.json"
    manifest = {"version": plan["version"], "frozen_before_smooth_spin_results": True,
                "files_sha256": {f: digest(HERE/f) for f in FROZEN}}

    def record(path, value):
        data = (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()
        if args.operation == "replay":
            require(path.read_bytes() == data, f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(data)

    if args.operation == "freeze":
        record(freeze, manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(pin == digest(freeze) and read(freeze) == manifest, "external pin and frozen smooth-spin inputs")
    results = HERE/"results"
    if args.operation == "capture":
        results.mkdir()
    record(results/"first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    output = analyze(plan, parent, baseline, blade, pin)
    record(results/"study.json", output)
    print(json.dumps({"status": "PASS", "primary": output["primary"], "study_sha256": digest(results/"study.json")}))


if __name__ == "__main__":
    main()
