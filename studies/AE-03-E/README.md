# AE-03-E · Battery range versus drive mass

**Doubling specific energy recovered four of twelve nominal missions.
Doubling motor and inverter power per kilogram recovered none at the original
250 Wh/kg carrier value.** The motor effect is real within the model and
easy to miss on a coarse grid.

## Resolving the gap between grid points

All nominal light cases failed the mass limit. The regional cases had no
positive mass solution at the original 250 Wh/kg. The main 192 arms, including
conventional and SAF comparators, yielded 100 conditional passes, 44 infeasible
results and 48 unsupported results. The 30 to 10 s step change produced a
maximum relative source-energy change of 0.000144%.

The first passing grid points were identical at both specific powers.
The [successor protocol](threshold-protocol.json) therefore asks how much
motor mass moves the boundary between those points. It reuses the same
distances and base temperature. All thresholds below are in Wh/kg. The
carrier column excludes housing. Usable pack values include the model's
0.8 usable fraction, 0.92 retained capacity and 12% housing mass.

| Synthetic mission | Carrier floor | Usable pack floor | Usable pack with 2× drive W/kg | Change |
|---|---:|---:|---:|---:|
| Light 100 km | 291.3 | 191.4 | 182.8 | −4.53% |
| Light 200 km | 410.5 | 269.8 | 257.7 | −4.49% |
| Light 300 km | 527.5 | 346.6 | 331.2 | −4.45% |
| Regional 336.25 km | 1,301.4 | 855.2 | 743.9 | −13.01% |
| Regional 672.5 km | 1,980.7 | 1,301.6 | 1,138.9 | −12.50% |
| Regional 1,008.75 km | 2,602.1 | 1,709.9 | 1,504.2 | −12.03% |

The mass limit binds throughout. Above 1,500 carrier Wh/kg these are
extrapolated mathematical requirements. No technology readiness is implied.
At 200 km, the nominal battery installation rises from 714 kg in the
prescribed-demand pass to 1,475 kg after feedback. At 500 Wh/kg it drops
to 508 kg and the assumed energy expense is €23.64 versus €19.42 for
conventional fuel. Energy expense alone leaves lifecycle economics unresolved.

[The threshold calculation](threshold.py) separates mass and volume into
a fixed term plus a term inversely proportional to carrier Wh/kg. It solves
the mass, volume and map constraints separately and verifies each active
boundary with direct solver calls 0.001 Wh/kg below and above. A zero-mass
drive gives an optimistic limiting case. See [all thresholds](threshold-result.json).
The next test should include discharge power, icing and thermal loads, a
measured pack-level derating curve, and an independent aircraft drag model.
[NASA's aircraft configurations](https://www.nasa.gov/eap-aircraft-concepts/aircraft-configurations/)
also distinguish battery-only and hybrid options. The latter would require
equal terminal charge and a complete fuel ledger.

## Shared mission model

[The solver](../matched_missions.py) calls the [native AE-03 engine](../../src/propulsion_architectures/model.py)
with the existing [light](../../reference_missions/light.json) and
[regional](../../reference_missions/regional.json) profiles. Their
[public reference scales](../../docs/provenance/original-register.md) identify approximate
power and payload. The component curves, timing, dry mass, installation limits
and prices are hypothetical. The 160 km pilot uses a +5 K offset. Main profiles
use half, one and one-and-a-half times each cruise distance with offsets of
0 and +20 K, keeping the same climb, payload and 900 s flown reserve. The
commercial study AE-10 uses a separate thrust-work model because shaft cards
cannot be transferred directly to jets.

The baseline shaft demand is prescribed at conventional departure mass R.
For fixed dry mass plus payload F and an alternative installation weighing C
on that profile, scale every segment by z and iterate z = (F + z C) / R.
This follows from the model's linear sizing at constant relative load.
Compare with F / (R − C), re-evaluate the native engine at the resulting power,
and reject loads outside its 5 MW limit. Fuel burn gives no in-flight mass relief.
A nonpositive denominator means this closure has no positive solution. It says
nothing about a different airframe. The model also checks installation volume,
temperature, overrating time and buffer sufficiency.

The three 30%-volume [AE-09 property cards](../saf-comparators.json) retain
their source result digest. They vary density and heating value at unchanged
engine performance. Their cost and feedstock eligibility is a separate question.
Economic figures cover modeled carrier withdrawal including reserve at assumed
prices on 13 December 2026. They exclude infrastructure, turnarounds and capital
costs. No system has flight, deployment or fuel approval.

## Reproduction

From this directory, run `python3.12 -B run.py --verify`. The command recomputes
the pilot and main results, checks the registered invariants and compares all
bytes with [the first capture](result.json). The [protocol](protocol.json)
precedes that capture. The result records SHA-256 digests of the local inputs.
The calculations use the Python standard library offline. Each sensitivity case
is a point in the specified grid. Repeated conditions provide no additional
independent measurements.

Run `python3.12 -B threshold.py --verify` to reproduce the additional
18 analytic bounds, including six limiting cases.
