"""Independent analytic ramps and map-enclosure counterexamples; T2 fixtures."""

from copy import deepcopy
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import unittest

from propulsion_architectures import evaluate as legacy_evaluate
from propulsion_ramp_envelope import screen

ROOT = Path(__file__).resolve().parents[3]


def fixtures():
    return (json.loads((ROOT / "reference_missions/light.json").read_text()),
            json.loads((ROOT / "component_cards/hydrogen_fc.json").read_text()))


def constant_drive_ramps(pairs, duration=10., fraction=.5, ramp_W_s=5.):
    mission, card = fixtures()
    mission["segments"] = [dict(mission["segments"][0], duration_s=duration,
                                 shaft_W=list(pair), reserve=True) for pair in pairs]
    for name in ("transmission", "motor", "inverter"):
        card["efficiency_maps"][name]["points"] = [[0, 1.], [1, 1.]]
    card["auxiliary_fraction"] = 0.
    card["buffer"]["efficiency"] = 1.
    rating = max(max(pair) for pair in pairs) * fraction
    card["buffer"]["ramp_fraction_per_s"] = ramp_W_s/rating
    return mission, card


def analytic_peak(pairs, duration, rating, ramp):
    # For a linear demand on one segment, f(t)=min(D(t),rating,f0+r*t).
    # Its deficit is the maximum of three affine functions. Convexity places
    # the maximum at an endpoint, including target/rating intersections.
    output, peak = 0., 0.
    for start, end in pairs:
        output = min(output, start, rating)
        peak = max(peak, start-output)
        output = min(end, rating, output+ramp*duration)
        peak = max(peak, end-output)
    return peak


class EnclosureTests(unittest.TestCase):
    def test_declining_start_counterexample_decimal(self):
        mission, card = fixtures()
        mission["segments"] = [dict(mission["segments"][0], duration_s=30,
                                     shaft_W=[120000, 60000], reserve=True)]
        legacy = legacy_evaluate(mission, card)
        result = screen(mission, card)
        D = Decimal
        exact = float(D(120000)*D("1.025")/(D(".98")*D(".94")*D(".96")*D(".96")))
        self.assertAlmostEqual(exact, 144880.09299464468)
        self.assertAlmostEqual(result["buffer_peak_lower_bound_W"], exact)
        self.assertAlmostEqual(result["buffer_peak_upper_bound_W"], exact)
        self.assertAlmostEqual(legacy["buffer_peak_W"], 107525.12206461665)
        self.assertGreater(1-legacy["buffer_peak_W"]/exact, .25)
        self.assertEqual(result["legacy_power_assessment"], "insufficient")
        self.assertGreater(result["proved_power_shortfall_W"], 37000)
        self.assertEqual(result["system_feasibility"], "not_assessed")

    def test_piecewise_constant_drive_encloses_exact_controller(self):
        for pairs, ramp in [([(10., 110.)], 5.), ([(10., 110.)], 20.),
                            ([(120., 60.)], 5.), ([(80., 80.)], 5.),
                            ([(100., 20.), (20., 120.)], 10.),
                            ([(20., 120.), (15., 15.), (15., 130.)], 4.)]:
            with self.subTest(pairs=pairs, ramp=ramp):
                mission, card = constant_drive_ramps(pairs, ramp_W_s=ramp)
                rating = max(max(pair) for pair in pairs)*.5
                exact = analytic_peak(pairs, 10., rating, ramp)
                widths = []
                for step in (10., 2., .5, .1):
                    result = screen(mission, card, fc_fraction=.5, step_s=step, trace=True)
                    lower, upper = (result[key] for key in
                                    ("buffer_peak_lower_bound_W", "buffer_peak_upper_bound_W"))
                    self.assertLessEqual(lower, exact+1e-10)
                    self.assertGreaterEqual(upper, exact-1e-10)
                    widths.append(upper-lower)
                    for row in result["enclosure_trajectory"]:
                        self.assertLessEqual(row["fc_end_lower_W"], row["fc_end_upper_W"]+1e-10)
                self.assertLessEqual(widths[-1], widths[0]+1e-10)
                self.assertLess(widths[-1], 2.)

    def test_efficiency_knots_are_enclosed_without_monotonicity_assumption(self):
        mission, card = constant_drive_ramps([(10., 110.)])
        card["efficiency_maps"]["motor"]["points"] = [[0, .9], [.3, .5], [.7, 1.], [1, .7]]
        card["efficiency_maps"]["inverter"]["points"] = [[0, .8], [.6, 1.], [1, .6]]
        result = screen(mission, card, step_s=10, trace=True)
        row = result["enclosure_trajectory"][0]
        # Independent explicit interpolation through the authored knots.
        def interpolate(points, x):
            for (a, fa), (b, fb) in zip(points, points[1:]):
                if a <= x <= b:
                    return ((b-x)*fa+(x-a)*fb)/(b-a)
            raise AssertionError("outside authored curve")
        for i in range(4001):
            power = 10+100*i/4000
            drive = 1.
            for name in ("transmission", "motor", "inverter"):
                drive *= interpolate(card["efficiency_maps"][name]["points"], power/110)
            demand = power/drive
            self.assertLessEqual(row["demand_lower_W"], demand+1e-10)
            self.assertGreaterEqual(row["demand_upper_W"], demand-1e-10)

    def test_instantaneous_ablation_and_saturation(self):
        mission, card = constant_drive_ramps([(10., 110.)])
        result = screen(mission, card, fc_fraction=.5, ablation="buffer_transients")
        self.assertEqual(result["buffer_peak_lower_bound_W"], 55.)
        self.assertEqual(result["buffer_peak_upper_bound_W"], 55.)

    def test_power_sufficiency_does_not_claim_system_feasibility(self):
        mission, card = constant_drive_ramps([(80., 80.)], duration=10000.)
        result = screen(mission, card)
        self.assertEqual(result["legacy_power_assessment"], "sufficient_under_assumptions")
        self.assertEqual(result["status"], "screened")
        self.assertEqual(result["energy_and_thermal_feasibility"], "not_assessed")

    def test_unknown_or_invalid_inputs_preserve_rejection(self):
        mission, card = fixtures()
        for key, value in (("step_s", float("nan")), ("fc_fraction", True)):
            with self.assertRaises(ValueError):
                screen(mission, card, **{key: value})
        wrong = deepcopy(card)
        wrong["chain"] = "battery"
        with self.assertRaises(ValueError):
            screen(mission, wrong)
        mission["segments"][0]["temperature_K"] = 330
        result = screen(mission, card)
        self.assertEqual(result["status"], "unsupported")
        self.assertNotIn("buffer_peak_upper_bound_W", result)

    def test_exact_inputs_options_and_model_are_hash_bound(self):
        mission, card = fixtures()
        result = screen(mission, card, step_s=15.)
        options = dict(step_s=15., fc_fraction=.6, ablation="none", trace=False)
        payload = dict(model_version="ae03-ramp-envelope-v1", mission=mission,
                       card=card, options=options)
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=True, allow_nan=False).encode("utf-8")
        self.assertEqual(result["input_binding"]["calculation_sha256"], hashlib.sha256(encoded).hexdigest())
        changed = screen(mission, card, step_s=7.5)
        self.assertNotEqual(result["input_binding"]["calculation_sha256"], changed["input_binding"]["calculation_sha256"])
        self.assertEqual(result["input_binding"]["mission_sha256"], changed["input_binding"]["mission_sha256"])
        mission["id"] += "-distinct-input"
        changed = screen(mission, card, step_s=15.)
        self.assertNotEqual(result["input_binding"]["mission_sha256"], changed["input_binding"]["mission_sha256"])


if __name__ == "__main__":
    unittest.main()
