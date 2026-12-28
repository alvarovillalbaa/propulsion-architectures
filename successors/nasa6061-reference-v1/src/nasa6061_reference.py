"""Partial, sourced 6061-T6 reference inputs; never a qualified strength card."""

import argparse
from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import sys


VERSION = "nasa6061-partial-reference/1.0.0"
_HERE = Path(__file__).resolve().parent
_PARAMETER_PATH = _HERE.parent / "parameters.json"
_PARAMETER_BYTES = _PARAMETER_PATH.read_bytes()
_PARAMETERS = json.loads(_PARAMETER_BYTES)
_PARAMETER_SHA256 = hashlib.sha256(_PARAMETER_BYTES).hexdigest()
_IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def _digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _kelvin(fahrenheit):
    return (fahrenheit-Decimal(32))*Decimal(5)/Decimal(9)+Decimal("273.15")


with localcontext() as _ctx:
    _ctx.prec = 50
    _MINIMUM_K = float(_kelvin(Decimal("0")))
    _MAXIMUM_K = float(_kelvin(Decimal("100")))


def evaluate(temperature_K):
    """Interpolate only the two identified report knots, without strength approval.

    Values are sourced legacy report inputs and a new linear interpolant. No
    uncertainty interval or specimen qualification is inferred from precision.
    """
    if (isinstance(temperature_K, bool) or not isinstance(temperature_K, (int, float))
            or not _MINIMUM_K <= temperature_K <= _MAXIMUM_K
            or not math.isfinite(temperature_K)):
        raise ValueError("temperature_K must be finite and inside the 0..100 degF reference domain")
    parameters = _PARAMETERS
    lower, upper = parameters["english_knots"]
    definitions = parameters["conversion_definitions"]
    with localcontext() as ctx:
        ctx.prec = 50
        D = Decimal
        low_F, high_F = D(lower["temperature_F"]), D(upper["temperature_F"])
        low_K, high_K = _kelvin(low_F), _kelvin(high_F)
        # Exported binary64 boundary temperatures select the exact source knots.
        # This prevents their finite representations from spuriously extrapolating.
        temperature = (low_K if temperature_K == _MINIMUM_K else
                       high_K if temperature_K == _MAXIMUM_K else D(str(temperature_K)))
        fraction = (temperature-low_K)/(high_K-low_K)
        def interpolate(name):
            return D(lower[name])+fraction*(D(upper[name])-D(lower[name]))
        lbm, inch, gravity = (D(definitions[k]) for k in
                             ("lbm_kg", "inch_m", "standard_gravity_m_s2"))
        density_factor, psi_factor = lbm/inch**3, lbm*gravity/inch**2
        density = float(interpolate("density_lbm_in3")*density_factor)
        modulus = float(interpolate("youngs_modulus_million_psi")*D(1_000_000)*psi_factor)
        reference_yield = float(interpolate("reported_yield_ksi")*D(1000)*psi_factor)
        temperature_F = float(low_F+fraction*(high_F-low_F))
    partial_card = {
        "id": parameters["parameterization_id"],
        "model": "linear_elastic_isotropic",
        "density_kg_m3": density,
        "youngs_modulus_Pa": modulus,
        "yield_strength_Pa": None,
        "temperature_min_K": _MINIMUM_K,
        "temperature_max_K": _MAXIMUM_K,
    }
    requested = {"temperature_K": temperature_K}
    return {
        "schema_version": VERSION,
        "parameterization_id": parameters["parameterization_id"],
        "input_sha256": _digest(requested),
        "parameter_file_sha256": _PARAMETER_SHA256,
        "implementation_sha256": _IMPLEMENTATION_SHA256,
        "calculation_sha256": _digest(dict(model=VERSION, input=requested,
                                           parameters=_PARAMETER_SHA256,
                                           implementation=_IMPLEMENTATION_SHA256)),
        "temperature_K": temperature_K, "temperature_F": temperature_F,
        "identity": deepcopy(parameters["identity"]),
        "evidence_class": parameters["evidence_class"],
        "interpolation": deepcopy(parameters["interpolation"]),
        "partial_material_card": partial_card,
        "isotropic_model_status": "consumer modeling assumption; not a validation of the source material",
        "reported_reference_yield_Pa": reference_yield,
        "reference_yield_status": "unqualified report input; excluded from the partial card",
        "qualified_allowable_stress_Pa": None,
        "strength_assessment": "not_available",
        "complete_propeller_material_card": None,
        "ready_for_full_propeller_screen": False,
        "measurement_uncertainty": None,
        "interpolation_prediction_uncertainty": None,
        "new_measurements": 0,
        "source": deepcopy(parameters["source"]),
        "limitations": deepcopy(parameters["limitations"]),
        "physical_feasibility": "not_established",
        "flight_authority": "none",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("temperature_K", type=float)
    args = parser.parse_args()
    try:
        result = evaluate(args.temperature_K)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
