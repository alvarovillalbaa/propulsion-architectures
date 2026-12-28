"""Reproduce the exploratory counterexample; preserve the first local receipt."""

import argparse
import hashlib
import json
from pathlib import Path

from propulsion_ramp_envelope import screen

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "docs/results/2026/11-16/ramp-envelope-v1.json"


def calculate():
    mission = json.loads((ROOT / "reference_missions/light.json").read_text())
    card = json.loads((ROOT / "component_cards/hydrogen_fc.json").read_text())
    mission["segments"] = [dict(mission["segments"][0], duration_s=30,
                                 shaft_W=[120000, 60000], reserve=True)]
    rows = []
    for step in (30., 15., 7.5, 1., .1):
        result = screen(mission, card, step_s=step)
        assert result["legacy_power_assessment"] == "insufficient"
        assert abs(result["buffer_peak_lower_bound_W"]-144880.09299464468) < 1e-7
        assert abs(result["buffer_peak_upper_bound_W"]-144880.09299464468) < 1e-7
        rows.append({key: result[key] for key in
                     ("step_s", "legacy_midpoint_peak_W", "legacy_installed_buffer_power_W",
                      "buffer_peak_lower_bound_W", "buffer_peak_upper_bound_W",
                      "proved_power_shortfall_W", "legacy_power_assessment", "input_binding")})
    paths = [ROOT / "src/propulsion_architectures/model.py",
             ROOT / "component_cards/hydrogen_fc.json",
             *sorted((ROOT / "successors/ramp-envelope-v1/src").rglob("*.py")),
             *sorted((ROOT / "successors/ramp-envelope-v1/tests").rglob("*.py")),
             Path(__file__).resolve()]
    return {
        "id": "ae03-ramp-envelope-v1-exploratory-diagnostic",
        "evidence_class": "authored_numerical_fixture",
        "analysis_timing": "Exploratory correction after legacy main-v2 outcomes; no preregistered claim",
        "counterexample": {"duration_s": 30, "shaft_W": [120000, 60000],
                           "initial_fc_W": 0, "card": "component_cards/hydrogen_fc.json"},
        "under_rating_fraction_at_30s": 1-rows[0]["legacy_midpoint_peak_W"]/rows[0]["buffer_peak_lower_bound_W"],
        "refinement": rows,
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "physical_validation": False,
        "system_energy_thermal_feasibility": "not_assessed",
        "historical_study_conclusions": "not_reissued",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.write and args.check:
        parser.error("choose --write or --check")
    result = calculate()
    if args.write:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        with TARGET.open("x") as target:
            target.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    if args.check:
        assert json.loads(TARGET.read_text()) == result, "Diagnostic/source drift: preserve first receipt and version the change"
    print(json.dumps({"status": "PASS", "receipt": str(TARGET.relative_to(ROOT)),
                      "checked": args.check, "written": args.write}))


if __name__ == "__main__":
    main()
