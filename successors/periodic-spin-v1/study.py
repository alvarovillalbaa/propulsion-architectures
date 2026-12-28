"""Freeze and replay periodic stiffness certificates for the flap model."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from beam import properties, state_matrix
from intervals import BITS, characteristic, classify, exponential, multiply

HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name("centrifugal-stiffening-v1")
FROZEN = ("README.md", "protocol.json", "beam.py", "intervals.py", "study.py", "audit.py", "tests/test_periodic.py")


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bind(plan):
    card, freeze = SOURCE/"card.json", SOURCE/"freeze.json"
    require(digest(card)==plan["source_card_sha256"] and digest(freeze)==plan["source_freeze_sha256"], "pinned beam source")
    manifest = read(freeze)["files"]
    policy = SOURCE/"protocol.json"
    require(manifest["card.json"]==digest(card) and manifest["protocol.json"]==digest(policy) and
            read(policy)["pi_decimal"]==plan["pi_decimal"], "same registered card and RPM conversion")
    return read(card)


def report(transition):
    coeffs = characteristic(transition)
    return {"characteristic_coefficients_dyadic":coeffs, **classify(coeffs)}


def summarize(cases):
    by_pair = {}
    for row in cases:
        group = by_pair.setdefault(str(row["low_rpm"]),{}).setdefault(str(row["dimension"]),{})
        counts = group.setdefault(row["damping"],Counter())
        counts[row["classification"]] += 1
    return by_pair


def analyze(plan, card, pin):
    eta, frequency2 = properties(card)
    pi = Q(plan["pi_decimal"])
    settings = plan["arithmetic"]
    require(settings["dyadic_bits"] == BITS and settings["scaled_infinity_norm_limit"] == "1/2", "fixed arithmetic configuration")

    @cache
    def phase(size, rpm, damping, time):
        spin = (rpm*pi/30)**2/frequency2
        matrix = state_matrix(size,eta,spin,Q(damping))
        return exponential(matrix,Q(time),settings["taylor_order"])

    rows = []
    high = plan["high_speed_rpm"]
    for low, dwells in plan["low_speed_and_dwells"].items():
        low = int(low)
        for size,t_lo,t_hi,damping in product(plan["basis_dimensions"],dwells,plan["high_speed_dwells"],plan["mass_damping_dimensionless"]):
            transition = multiply(phase(size,high,damping,t_hi),phase(size,low,damping,t_lo))
            rows.append({"low_rpm":low,"high_rpm":high,"dimension":size,"low_dwell":t_lo,
                         "high_dwell":t_hi,"damping":damping,**report(transition)})
    control = plan["frozen_speed_controls"]
    refs = []
    for size,rpm in product(plan["basis_dimensions"],control["speeds_rpm"]):
        refs.append({"rpm":rpm,"dimension":size,**report(phase(size,rpm,control["damping_dimensionless"],control["dwell"]))})
    require(len(rows)==216 and len(refs)==9,"complete prescribed design")
    primary = [row for row in rows if row["low_rpm"]==1500 and row["damping"]=="1/4"]
    paired = {}
    for row in primary:
        key = (row["low_dwell"],row["high_dwell"])
        paired.setdefault(key,[]).append(row["classification"])
    inference = {"three_term_counts":Counter(r["classification"] for r in primary if r["dimension"]==3),
                 "all_three_basis_dimensions_grow":sum(v==["real_growth"]*3 for v in paired.values()),
                 "all_fixed_speed_controls_decay":all(r["classification"]=="decay" for r in refs)}
    return {"version":plan["version"],"freeze_sha256":pin,"reference_frequency_squared_s_minus_2":frequency2,
            "normalized_root_radius":eta,"rows":rows,"controls":refs,"summary":summarize(rows),"primary":inference}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation",choices=("freeze","capture","replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE/"protocol.json")
    card = bind(plan)
    freeze = HERE/"freeze.json"
    manifest = {"version":plan["version"],"before_first_periodic_spin_spectra":True,
                "files_sha256":{f:digest(HERE/f) for f in FROZEN}}

    def store(path, data):
        value = (json.dumps(data,default=str,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
        if args.operation=="replay":
            require(path.read_bytes()==value, f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(value)

    if args.operation=="freeze":
        store(freeze,manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(pin==digest(freeze) and read(freeze)==manifest,"external pin and unchanged spin study")
    out = HERE/"results"
    if args.operation=="capture":
        out.mkdir()
    store(out/"first-attempt.json",{"exclusive":True,"freeze_sha256":pin})
    result = analyze(plan,card,pin)
    store(out/"study.json",result)
    print(json.dumps({"status":"PASS","primary":result["primary"],"study_sha256":digest(out/"study.json")}))


if __name__=="__main__":
    main()
