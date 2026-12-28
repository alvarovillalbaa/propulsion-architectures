"""Post-capture descriptive interval analysis; no solver or case selection."""

import argparse
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
import hashlib
import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[4]
STAGE = REPO / "successors/centrifugal-stiffening-v1"
OUTPUT = Path(__file__).with_name("centrifugal-stiffening-derived-comparisons.json")
EXPECTED = {"results/study.json": "85df5f0cd3e9a675ff2901f5f0fea9e948458d050ca4e9c1c14e4f287fb71029",
            "results/independent.json": "ff4aa681496d02674722dff18b5905a30c1c82759804fd55328f5ecd55495dad",
            "card.json": "619cde67a6eb511deab250d7f9a4db67cfd083349fb5445e8c1f15d66d760db6"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def interval(value):
    assert isinstance(value, list) and len(value) == 2
    a, b = map(Fraction, value)
    assert a <= b
    return a, b


def outward(bounds):
    answer = []
    for value, rounding in zip(bounds, (ROUND_FLOOR, ROUND_CEILING)):
        context = Context(prec=70, rounding=rounding)
        d = context.divide(Decimal(value.numerator), Decimal(value.denominator))
        answer.append("0" if not d else str(d))
    return answer


def quotient(a, b):
    assert b[0] > 0
    values = [x / y for x in a for y in b]
    return min(values), max(values)


def calculate():
    assert all(sha(STAGE / p) == h for p, h in EXPECTED.items())
    study, independent, card = (json.loads((STAGE / p).read_bytes()) for p in EXPECTED)
    assert independent["status"] == "PASS" and not independent["errors"]
    refs = {r["case_id"]: r for r in independent["continuum_references"]}
    finest = {r["case_id"]: r["result"] for r in study["primary_results"] if r["elements"] == 64}
    assert len(refs) == len(finest) == 6 and all(r["status"] == "certified_reference" for r in refs.values())
    chord, thickness = (Fraction(card["geometry"][key]) for key in ("chord_m", "thickness_m"))
    area, inertia = chord * thickness, chord * thickness ** 3 / 12
    rows = []
    for shape in ("uniform", "outward_triangular"):
        zero = refs["nasa6061-" + shape + "-rpm0"]
        for rpm in ("0", "1500", "3000"):
            identity = "nasa6061-" + shape + "-rpm" + rpm
            ref, primary = refs[identity], finest[identity]
            axial, moment = interval(ref["root_axial_force_N"]), interval(ref["root_bending_moment_N_m"])
            stress = tuple(axial[k] / area + moment[k] * thickness / (2 * inertia) for k in (0, 1))
            ratios = {key: (Fraction(1), Fraction(1)) if rpm == "0" else
                      quotient(interval(ref[key]), interval(zero[key]))
                      for key in ("tip_deflection_m", "load_work_J")}
            rows.append({"case_id": identity, "load_shape": shape, "rpm": rpm,
                "tip_deflection_m": ref["tip_deflection_m"], "load_work_J": ref["load_work_J"],
                "root_axial_force_N": ref["root_axial_force_N"],
                "root_bending_moment_N_m": ref["root_bending_moment_N_m"],
                "root_positive_surface_normal_stress_Pa": outward(stress),
                "maximum_abs_FE_normal_stress_Pa": primary["maximum_abs_FE_normal_stress_Pa"],
                "ratio_to_zero_rpm": {k: outward(v) for k, v in ratios.items()},
                "percent_reduction_vs_zero_rpm": {k: outward((100 * (1 - v[1]), 100 * (1 - v[0]))) for k, v in ratios.items()}})
    by_id = {r["case_id"]: r for r in rows}
    zero, high = (by_id["nasa6061-uniform-rpm" + rpm] for rpm in ("0", "3000"))
    low_stress, high_stress = interval(zero["root_positive_surface_normal_stress_Pa"]), interval(high["root_positive_surface_normal_stress_Pa"])
    stress_ratio = quotient(high_stress, low_stress)
    counterexample = {"same_load_shape": "uniform", "compared_rpm": ["0", "3000"],
        "tip_deflection_strictly_lower": interval(high["tip_deflection_m"])[1] < interval(zero["tip_deflection_m"])[0],
        "root_positive_normal_stress_strictly_higher": high_stress[0] > low_stress[1],
        "stress_percent_increase": outward((100 * (stress_ratio[0] - 1), 100 * (stress_ratio[1] - 1))),
        "scope": "Numerical continuum-model root-surface contrast, not a global stress bound, physical measurement or material-strength assessment."}
    assert all(counterexample[k] for k in ("tip_deflection_strictly_lower", "root_positive_normal_stress_strictly_higher"))
    return {"schema": "ae03-centrifugal-descriptive-analysis/1.0.0", "study_id": study["study_id"],
        "analysis_timing": "Post-capture descriptive analysis of all six retained cases; no new cases or prospective hypothesis claim.",
        "inputs_sha256": EXPECTED, "source_sha256": sha(Path(__file__)), "rows": rows,
        "root_stress_counterexample": counterexample,
        "limits": ["Outward interval arithmetic uses already retained rigorous reference intervals for the fixed mathematical model.",
                   "These are not physical input uncertainty intervals. Source density/modulus precision and stock applicability remain unchanged.",
                   "The FE maximum-normal-stress field is retained as an approximation; the interval stress contrast is at the root only.",
                   "Load work and geometric incremental potential are not propeller efficiency, spin-up energy or shaft-power savings.",
                   "Qualified strength, fatigue, aerodynamic loading, rotor readiness and physical validation remain unknown."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    value = calculate()
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if args.check:
        assert OUTPUT.read_bytes() == raw, "derived comparison replay differs"
    else:
        with OUTPUT.open("xb") as stream:
            stream.write(raw)
    print(json.dumps({"status": "PASS_DESCRIPTIVE_REPLAY" if args.check else "DESCRIPTIVE_ANALYSIS_RETAINED",
        "rows": len(value["rows"]), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "root_stress_counterexample": value["root_stress_counterexample"]}, sort_keys=True))
