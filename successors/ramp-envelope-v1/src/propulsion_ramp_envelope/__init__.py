"""Exploratory continuous-demand buffer power screen, version 1.

The frozen AE-03 0.1.1 energy/thermal model remains a separate legacy API.
"""

import hashlib
import json
import math

from propulsion_architectures.model import efficiency, evaluate as legacy_evaluate

__version__ = "1.0.0"
__all__ = ["screen"]


def _demand(card, power, peak, auxiliary):
    load = power / peak
    drive = math.prod(efficiency(card, name, load)
                      for name in ("transmission", "motor", "inverter"))
    return power / drive * (1 + auxiliary)


def _demand_bounds(card, p0, p1, peak, auxiliary):
    """Interval arithmetic; extrema of each linear map occur at knots/endpoints."""
    low, high = sorted((p0, p1))
    minimum_drive, maximum_drive = 1., 1.
    for name in ("transmission", "motor", "inverter"):
        values = [efficiency(card, name, low / peak),
                  efficiency(card, name, high / peak)]
        values.extend(y for x, y in card["efficiency_maps"][name]["points"]
                      if low / peak < x < high / peak)
        minimum_drive *= min(values)
        maximum_drive *= max(values)
    # The extrema of different maps need not coincide: this is an enclosure,
    # deliberately not an exact optimization of their product.
    return (low / maximum_drive * (1 + auxiliary),
            high / minimum_drive * (1 + auxiliary))


def screen(mission, card, *, step_s=30, fc_fraction=.6, ablation="none", trace=False):
    """Bound buffer peak power for continuous prescribed linear shaft ramps.

    FC output follows demand up to rating, ramps upward at the declared rate,
    and curtails instantly downward. Bounds enclose that assumed controller;
    they do not substitute midpoint FC states for its continuously varying
    demand. Energy, heat and complete system feasibility are not recomputed.
    """
    if card.get("chain") != "hydrogen_fc":
        raise ValueError("The ramp power screen requires hydrogen_fc")
    baseline = legacy_evaluate(mission, card, step_s=step_s,
                               fc_fraction=fc_fraction, ablation=ablation)
    options = dict(step_s=step_s, fc_fraction=fc_fraction, ablation=ablation, trace=trace)
    def digest(value):
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=True, allow_nan=False).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()
    binding = {
        "canonicalization": "UTF-8 Python JSON; sorted keys; compact separators; ASCII escapes; no NaN",
        "mission_sha256": digest(mission), "card_sha256": digest(card),
        "options_sha256": digest(options),
        "calculation_sha256": digest(dict(model_version="ae03-ramp-envelope-v1",
                                          mission=mission, card=card, options=options)),
        "resolved_options": options,
    }
    result = {
        "model_version": "ae03-ramp-envelope-v1",
        "legacy_model_version": "0.1.1",
        "mission_id": mission["id"], "card_id": card["id"],
        "evidence_class": "synthetic_fixture",
        "input_binding": binding,
        "status": "unsupported" if baseline["status"] == "unsupported" else "screened",
        "system_feasibility": "not_assessed",
        "energy_and_thermal_feasibility": "not_assessed",
        "method": "conservative interval enclosure of continuous-demand FC ramp law",
        "rounding": "ordinary binary64 arithmetic; comparisons allow 1e-9 relative rounding",
        "limitations": [
            "Power-only screen; midpoint energy and thermal results remain legacy evidence.",
            "Conservative extrema may occur at different times; an upper bound is not an observed peak.",
            "Assumed dispatch and synthetic maps have no physical validation.",
            "No aircraft, hardware, fuel compatibility or certification conclusion.",
        ],
    }
    if result["status"] == "unsupported":
        result["reasons"] = baseline["constraints"]
        return result
    peak = max(max(s["shaft_W"]) for s in mission["segments"])
    auxiliary = 0 if ablation == "auxiliaries" else card["auxiliary_fraction"]
    rating = baseline["converter_rating_W"]
    buffer = card["buffer"]
    ramp = rating * buffer["ramp_fraction_per_s"]
    lower_fc, upper_fc, peak_lower, peak_upper, elapsed = 0., 0., 0., 0., 0.
    rows = []
    for segment in mission["segments"]:
        intervals = math.ceil(segment["duration_s"] / step_s)
        dt = segment["duration_s"] / intervals
        a, b = segment["shaft_W"]
        for i in range(intervals):
            p0, p1 = a + (b-a)*i/intervals, a + (b-a)*(i+1)/intervals
            d0, d1 = (_demand(card, p, peak, auxiliary) for p in (p0, p1))
            low_demand, high_demand = _demand_bounds(card, p0, p1, peak, auxiliary)
            if ablation == "buffer_transients":
                lower = max(0., max(d0, d1)-rating) / buffer["efficiency"]
                upper = max(0., high_demand-rating) / buffer["efficiency"]
                next_lower = min(low_demand, rating)
                next_upper = min(d1, rating)
            else:
                # Instantaneous downward curtailment, then at most ramp*dt rise.
                start_upper = min(upper_fc, d0, rating)
                start_lower = min(lower_fc, d0, rating)
                target_lower = min(low_demand, rating)
                # At every point output >= min(start_lower,target_lower).
                lower_output = min(start_lower, target_lower)
                upper = max(0., high_demand-lower_output) / buffer["efficiency"]
                next_lower = min(target_lower, start_lower+ramp*dt)
                next_upper = min(d1, rating, start_upper+ramp*dt)
                # Endpoint deficits use upper bounds on output, hence provide
                # lower bounds on the largest actual deficit in this interval.
                lower = max(0., d0-start_upper, d1-next_upper) / buffer["efficiency"]
            next_lower = min(next_lower, next_upper)
            lower_fc, upper_fc = next_lower, next_upper
            peak_lower, peak_upper = max(peak_lower, lower), max(peak_upper, upper)
            if trace:
                rows.append({"time_s": elapsed, "dt_s": dt,
                             "demand_lower_W": low_demand, "demand_upper_W": high_demand,
                             "fc_end_lower_W": lower_fc, "fc_end_upper_W": upper_fc,
                             "buffer_peak_lower_W": lower, "buffer_peak_upper_W": upper})
            elapsed += dt
    available = baseline["buffer_available_W"]
    tolerance = 1e-9 * max(1., peak_upper, available)
    assessment = ("insufficient" if available < peak_lower-tolerance else
                  "sufficient_under_assumptions" if available >= peak_upper-tolerance else
                  "indeterminate")
    result.update(
        buffer_peak_lower_bound_W=peak_lower,
        buffer_peak_upper_bound_W=peak_upper,
        legacy_midpoint_peak_W=baseline["buffer_peak_W"],
        legacy_installed_buffer_power_W=available,
        legacy_power_assessment=assessment,
        proved_power_shortfall_W=max(0., peak_lower-available),
        conservative_power_shortfall_W=max(0., peak_upper-available),
        conservative_power_only_buffer_mass_kg=peak_upper/buffer["power_W_kg"],
        power_only_mass_boundary="Excludes energy-capacity sizing and system feasibility",
        converter_rating_W=rating,
        initial_fc_output_W=0.,
        ablation=ablation, fc_fraction=fc_fraction, step_s=step_s,
    )
    if trace:
        result["enclosure_trajectory"] = rows
    return result
