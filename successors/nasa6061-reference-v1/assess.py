"""Reproduce a partial material reference assessment without overwriting evidence."""

from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/"src"))
from nasa6061_reference import evaluate


def assess():
    protocol = json.loads((HERE/"assessment-protocol.json").read_text())
    rows = []
    for fahrenheit in protocol["temperatures_F"]:
        with localcontext() as ctx:
            ctx.prec = 40
            kelvin = float((Decimal(fahrenheit)-32)*5/9+Decimal("273.15"))
        result = evaluate(kelvin)
        assert result["qualified_allowable_stress_Pa"] is None
        assert result["partial_material_card"]["yield_strength_Pa"] is None
        assert result["ready_for_full_propeller_screen"] is False
        beam = protocol["beam_example"]
        inertia = beam["chord_m"]*beam["thickness_m"]**3/12
        deflection = beam["thrust_N"]*beam["span_m"]**3 / (
            8*beam["blade_count"]*result["partial_material_card"]["youngs_modulus_Pa"]*inertia)
        rows.append({"source_temperature_F": fahrenheit, "reference": result,
                     "illustrative_unprestressed_tip_deflection_m": deflection,
                     "strength_and_full_propeller_assessment": "withheld_unqualified_allowable"})
    paths = [HERE/"parameters.json", HERE/"assessment-protocol.json", HERE/"assess.py",
             *sorted((HERE/"src").glob("*.py")), *sorted((HERE/"tests").glob("*.py"))]
    return {"protocol_id": protocol["protocol_id"], "stage": protocol["stage"],
            "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
            "scheduled_temperature_checks": len(protocol["temperatures_F"]),
            "attempted_temperature_checks": len(rows), "rows": rows,
            "new_measurements": 0, "independent_holdout": False,
            "physical_validation": False, "qualified_strength_allowable": False}


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--write"], ["--check"]):
        raise SystemExit("usage: assess.py [--write|--check]")
    result = assess()
    target = HERE/"results/reference-assessment.json"
    if sys.argv[1:] == ["--write"]:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    if sys.argv[1:] == ["--check"] and result != json.loads(target.read_text()):
        raise SystemExit("source/reference assessment differs; preserve first result and create a successor")
    print(json.dumps({"status": "PASS", "assessment": result}, sort_keys=True, indent=2, allow_nan=False))
