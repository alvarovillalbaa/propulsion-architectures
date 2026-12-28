# Continuous-ramp buffer power screen v1

Exploratory correction, 2026-11-16. Public API/model identifier:
`propulsion_ramp_envelope.screen`, `ae03-ramp-envelope-v1`.
Python 3.11+, standard library only. From the repository root:

```sh
PYTHONPATH=src:successors/ramp-envelope-v1/src python3.12 -m propulsion_ramp_envelope examples/optimize-buffer.json
PYTHONPATH=src:successors/ramp-envelope-v1/src python3.12 -m unittest discover -s successors/ramp-envelope-v1/tests
PYTHONPATH=src:successors/ramp-envelope-v1/src python3.12 successors/ramp-envelope-v1/diagnose.py --check
```

The input has `mission`, `card`, and optional `options` using existing AE-03
cards. Supported options are `step_s`, `fc_fraction`, `ablation`, and `trace`.
This successor only accepts `hydrogen_fc`. Python usage:

```python
from propulsion_ramp_envelope import screen
result = screen(mission, card, step_s=7.5, trace=True)
```

Every output binds the exact JSON mission, card, resolved options and model ID
with SHA-256. Canonicalization uses UTF-8 Python JSON with sorted keys, compact
separators, ASCII escaping and `allow_nan=False`; it is explicitly described
in `input_binding`. The calculation hash includes all three inputs and model
version. These hashes bind inputs, not physical validity or permission to use data.

## Counterexample and correction boundary

The frozen [0.1.1 model](../../src/propulsion_architectures/model.py) evaluates
shaft demand at interval midpoints. Its buffer peak correction covers a
constant demand interval's FC startup, but omits the prescribed shaft ramp's
endpoint demand. With the existing hydrogen card, a 30 s first segment falling
from 120 kW to 60 kW reports 107,525.122 W peak buffer power. At time zero, the
stopped FC necessarily requires **144,880.093 W** stored buffer power under the
same drive and discharge efficiencies. The reported peak is 25.8% too small.

The successor returns lower and conservative upper bounds on peak stored buffer
power, compares them with the legacy installed buffer power, and reports a
power-only buffer mass upper bound. It does **not** return a corrected system
feasibility decision. In particular, legacy midpoint energy withdrawal and
thermal integration are not recomputed or qualified for continuous dispatch.

`legacy_power_assessment` is `insufficient` only when a witnessed lower bound
exceeds installed power; `sufficient_under_assumptions` requires the complete
upper bound to fit; otherwise it is `indeterminate`. An upper-bound shortfall
alone is not proof that the legacy installation actually fails. Even power
sufficiency says nothing about energy capacity or aircraft feasibility.

## Derivation and verification

This uses the explicitly assumed demand/dispatch equations in the existing
[model reference](../../docs/references/model.md), without importing a physical
FC law. Let `D(t)=P(t)*(1+a)/(eta_transmission*eta_motor*eta_inverter)`.
Each map is piecewise linear in prescribed shaft load. On one time interval,
the minimum and maximum of each individual efficiency lie at its interval
endpoints or enclosed map knots. Combining minimum shaft power with maximum
efficiencies bounds demand below; maximum shaft power with minimum efficiencies
bounds it above. The component extrema need not coincide, so these bounds can
be conservative and remain valid for nonmonotone maps.

For assumed FC output `f`, target `min(D,rating)`, upward rate `r`, and immediate
downward curtailment, maintain endpoint bounds `[L,U]` starting from `[0,0]`.
At the next interval start, curtail each bound by the new endpoint demand and
rating. Throughout that interval, output is at least the lesser of its start
lower bound and minimum target. Its end lower bound is the lesser of minimum
target and start lower bound plus `r*dt`. Its end upper bound is no greater than
end demand, rating, or start upper bound plus `r*dt`. This also encloses falling
demand followed by renewed acceleration; no midpoint output is carried forward
as though it were the actual continuous state.

The peak upper bound is `(maximum demand - minimum output)/buffer efficiency`,
clamped at zero. Endpoint demand minus the corresponding output **upper** bound
provides a lower bound on actual peak deficit. The instantaneous-response
ablation instead uses `max(0,D-rating)/buffer efficiency`. All arithmetic is
binary64, with 1e-9 relative comparison tolerance; this is a numerical enclosure,
not machine-checked interval arithmetic.

Independent tests use Decimal for the 25.8% counterexample. With constant drive
efficiencies and a linear demand segment, the exact assumed response is
`f(t)=min(D(t),rating,f_start+r*t)`. Its deficit is a maximum of affine functions,
so the exact segment peak occurs at an endpoint. Tests use this result across
rising/falling demands, demand discontinuities, ramp-limited and rating-limited
responses, and decreasing-then-increasing demand. Further tests enclose dense
independently interpolated nonmonotone-map points and check refinement.

These are authored numerical fixtures, not held-out empirical evidence or a new
confirmatory study. Source and results of frozen pilot/main v2 remain byte
identical, and their replay commands retain the original 0.1.1 semantics.
The historical first segment is constant; the new counterexample does not by
itself prove a change to historical comparative conclusions. Other ramp and
dispatch discrepancies require separate investigation before reissuing a study.

The [exploratory diagnostic and verification receipt](../../docs/results/2026/11-16/ramp-envelope-verification.md)
records the source-bound counterexample and checks. `diagnose.py --write` creates
the first receipt exclusively and refuses to overwrite it; `--check` reproduces it.
