# AE-03-H2 · Is hydrogen limited by installation volume?

**An extra 50% of volume rescued none of four failed combustion cases.**
For the longer regional trips, structural and equipment mass deserve at least
as much attention as available space. This conclusion applies only to these
hypothetical cards. The six light fuel-cell cases passed the screen and all six
regional fuel-cell cases exceeded the shaft map. Consequently the fuel-cell
branch has no eligible failed case for the volume hypothesis.

## What changes the decision

Of 12 matched hydrogen combustion missions, eight passed and four failed.
The latter comprise the two longest regional distances at both temperatures.
A lighter vessel alone rescued two. Doubling converter power density or
doubling cooling capacity per unit mass each rescued two. Combining the
three improvements and cutting volume overhead rescued all four. This is
a sensitivity experiment. Whether these improvements can coexist is unknown.

At 672.5 km under baseline temperatures, the installation ceiling is 6,500 kg
and 16 m³. Required sizing includes the modeled reserve.

| Chain | Installed kg | Installed m³ | Energy expense, EUR | Screen |
|---|---:|---:|---:|---|
| Conventional | 5,852 | 6.24 | 918 | Conditional pass |
| Hydrogen combustion | 7,115 | 14.61 | 2,635 | Mass fails |
| Fuel cell with buffer, nominal | Unknown | Unknown | Unknown | Beyond power map |
| Fuel cell with buffer, combined improvements | 7,976 | 11.44 | 1,820 | Mass fails |

At 1,008.75 km combustion also exceeds the volume envelope. The model therefore
supports a packaging concern without establishing a universal bottleneck.
All 240 main arms include 170 conditional, 46 infeasible and 24 unsupported
results. Maximum relative source-energy change under 30 to 10 s refinement
was 0.00183%. The fuel-cell buffer starts charged and contributes electrical
energy in addition to hydrogen. Its stored energy, peak power and mass are
retained.

## Why aircraft adoption is a separate question

[Clean Aviation's hydrogen assessment](https://www.clean-aviation.eu/media/publications/hydrogen-powered-aviation)
identifies tank and propulsion development, fleet investment, airport
infrastructure and certification as coupled barriers.
[EASA's hydrogen hazards discussion](https://www.easa.europa.eu/en/downloads/144480/en#page=19)
also covers cryogenic storage, boil-off and ground operations. None of these
hazards is quantified by our assumed storage-loss or volume parameters.
A safety ranking would need evidence on failure frequency, consequences,
operating exposure and mitigations. The AE-08 inert-fluid work cannot
substitute for a qualified cryogenic model. A useful next test would replace
the hypothetical regional mass and cooling curves with traceable installed
component data and add realistic ground dwell and turnaround costs.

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
