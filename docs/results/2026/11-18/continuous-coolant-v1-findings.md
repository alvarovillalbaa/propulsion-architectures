# Continuous coolant peaks under prescribed dispatch

The [frozen successor](../../../../successors/continuous-coolant-v1/README.md)
encloses all 36 required-demand thermal conditions. Thirty-five upper maximum
temperatures are below the synthetic card's 355 K limit; one lower maximum
exceeds it. This is a comparison within an authored model, with no measured
cooling or aircraft qualification. The parent buffer resource failures remain.

The first capture and first independent audit both passed numerical checks.
The [raw study](../../../../successors/continuous-coolant-v1/results/study.json),
[independent audit](../../../../successors/continuous-coolant-v1/results/independent.json),
[36-row table](continuous-coolant-cases.csv) and
[summary](continuous-coolant-summary.json) retain every outcome. There was no
outcome-selected refinement, replacement case or revised threshold.

## Scope and principal result

The six inherited shaft-demand profiles and three FC fractions supply 18
dispatch cases. Each is evaluated with original segment ambients and a constant
320 K authored stress, at the upper edge of the native ambient map domain.
Initial coolant temperature equals the first scenario ambient. Thermal state
continues through cell boundaries, power reversals and ambient jumps. Cooling
capacity 230,716.67763398407 J/K and conductance 4,272.531067296001 W/K are the
native executed binary64 design coefficients, fixed before the new capture.
Maps have no temperature derating inside the declared domain; that is an
assumption, not an observed equipment property.

For the constant 120 kW / 300 s profile, FC fraction 1.0 and 320 K ambient, the
continuous maximum lies in **355.551303651–355.553752582 K**. This exceeds the
authored 355 K limit despite an unresolved inherited buffer-resource comparison.
The old midpoint result, 355.542975479 K, also failed that limit, but lies below
the new continuous enclosure. No newly discovered classification reversal is
claimed for this case. With original ambient, its maximum is instead
323.701303651–323.703752582 K.

| Comparison | Pass / resolved | Fail / unresolved | Indeterminate |
| --- | ---: | ---: | ---: |
| Temperature versus 355 K | 35 | 1 | 0 |
| Maximum-temperature width at most 0.05 K | 15 | 21 | — |
| Buffer resources plus temperature | 2 | 19 | 15 |

The largest temperature width is about 0.271480 K, for the 60 s reversal at FC
fraction 1.0. Keep all 21 width failures unresolved. The temperature comparisons
can still resolve because their bounds lie wholly on one side of the limit.
The two compound passes establish only those two inequalities; complete system
mass/volume, mission feedback, component qualification and actual feasibility
remain unknown. The inherited nine deficient buffers appear in both ambients
(18 failed conditions); the distinct thermal failure adds the nineteenth.

## Continuous peak and signed heat accounting

Whole-cell bounds on waste power drive monotone constant-forcing comparison
solutions of `C*T' = Q-UA*(T-A)`. Their endpoint upper values bound the entire
cell peak, while actual endpoint lower bounds witness a lower peak. Thus no
sampled actual endpoint maximum is substituted for the continuous maximum.
The [derivation](../../../../successors/continuous-coolant-v1/reference.md)
states the exact-coefficient and mathematical applicability limits.

Signed rejection is integrated as `UA*integral(T-A) dt`; negative environmental
heat transfer is preserved. Coolant input, rejection and storage-change
intervals close by residual containment of zero in every retained condition and
level. This interval identity does not identify a single trajectory or measured
heat balance. For the hot thermal-failure case, coolant input is enclosed by
39.489409–39.543620 MJ, signed rejection by 31.287131–31.340776 MJ and storage
increase by 8.202279–8.202844 MJ. These dependent intervals are not independent
physical error bars and their endpoints should not be subtracted as point data.

Legacy maximum temperature lies below the continuous interval in 21 conditions,
above it in two, and overlaps it within the registered 1 microkelvin guard in
13. These are numerical comparisons of the same required-demand model, not
evidence of equipment accuracy. Required shaft dispatch assumes the required
buffer exists. Actual delivered temperature remains unknown when installed
resources or failure dynamics do not support it.

## Verification boundary

Four fixed meshes produce 144 level-condition rows. A separate exact-Fraction
power calculation and Decimal80 thermal recurrence check 1,080 interval
containments / 2,160 endpoint containments over 156,060 rational local cells
and 312,120 thermal cell updates. The primary uses directed Decimal60 Taylor
exponential bounds; the reference uses correctly rounded library exponentials
with adjacent representable brackets. They share source maps and the written
derivation, so this is independent arithmetic, not experimental replication or
a formal proof of the derivation.

Twelve authored analytical controls on Python 3.11 and 3.12 include a pulse
whose interior maximum exceeds an endpoint-only screen, signed environmental
heating, state carry, positive integration weights and independent closed
solutions. Exact replay, scoped tamper refusals, native checks and raw-binding
preservation are recorded in the [verification receipt](continuous-coolant-verification.json).
The native optimizer and failed buffer-energy v1 adapter are not changed or
reissued. No NASA voltage fit, physical heat-transfer calibration, new
measurement, fresh installation, publication, hardware or operating authority
is introduced. Full installation/demand feedback and empirical cooling/FC
response are the next substantive gaps.
