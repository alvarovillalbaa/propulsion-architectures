# AE-03: complete-boundary propulsion-chain sensitivity

Last updated: 2026-11-04

## Abstract

The authoritative v2 study compares five shaft-driven propulsion chains at an identical
prescribed task. Sixteen synthetic family/world groups generate 96 main mission
profiles and 3,264 scheduled evaluations, including four individual boundary
omissions, a separately labeled speculative maturity scenario and four fuel-cell
rating choices. All evaluations completed: 2,240 satisfy the declared model
inequalities and 1,024 are infeasible. No execution errors were excluded.
Carrier-only mass rankings reverse after full installation accounting in all
96 profiles. Optimizing fuel-cell rating gives a 0.781% conditional mass reduction
(synthetic group-bootstrap interval 0–2.342%), not supporting the frozen 2% decision
threshold. No actual-aircraft, fuel-approval or physical-feasibility conclusion
follows from these invented component maps.

## Problem, intended use and evidence

Energy carrier and conversion architecture are separate choices. The library
represents battery → inverter/motor → shaft, conventional fuel → combustion →
shaft, conditional compatible SAF → the same combustion chain, hydrogen → fuel
cell plus initially charged buffer → inverter/motor → shaft, and conceptual
hydrogen combustion → shaft. Electric propulsion remains the primary design
direction; combustion serves as a reference. Jet-thrust architectures, hover
and aircraft aerodynamic redesign require different models.

The independent user is a researcher asking which installed storage, converter,
buffer or thermal performance would be required under their prescribed mission.
Inputs, component-card schema, CLI, mass/volume ledger and comparison generator
work offline. The outputs expose missing feasibility evidence rather than hiding
it behind an apparent optimum. No customer demand or financial viability is
established.

The [source register](../docs/provenance/original-register.md) distinguishes retrieved primary
references from assumptions. NASA's historical X-57 Mod IV specification fixes
a 120 kW light electric reference scale and 172 mph design cruise. ATR's June
2022 sheet fixes a two-engine, 2400 SHP-per-engine regional reference scale; its
website supplies the 1345 km maximum-passenger range anchor. The reference
missions deliberately retain two different classes, not one invented universal
aircraft. Light payload, task fractions, reserve, regional cruise speed and
installation limits are explicitly chosen research inputs. No actual flight
time history, simultaneous payload/range capability or alternative-chain
installation is validated. Hence results are threshold/sensitivity evidence,
not measured reference-aircraft reproduction.

ICAO's historical drop-in discussion motivates holding a conditionally compatible
engine fixed; no specific blend/engine is selected or approved. NASA NTRS
20240008078's abstract motivates integrated storage/conversion/thermal accounting;
the unavailable full PDF contributes no numerical values or equations here.
EASA's hub is recorded solely for future applicability assessment. No regulatory
requirement is represented as demonstrated compliance.

All component curves and numeric properties are T2 synthetic fixtures. Curve
provenance, map domains, reject-extrapolation policy, held-out interpolation
points and correlated uncertainty are embedded in each card. Actual manufacturer
maps and independent measured validation remain unavailable; all five branches
are data-limited for real equipment, even when their mathematical constraints
pass. Private research and offline reproduction are authorized; no third-party
curves or source images are redistributed.

## Protocol and methods

The [v2 pilot protocol](../experiments/pilot-v2-protocol.json) was committed before
272 evaluations across four synthetic groups. It found 199 conditional and 73
infeasible results; fixed and optimized fuel-cell choices had equal conditional
mass in the eligible pilot pairs. The main protocol was separately committed
before execution, using that pilot for a bounded sensitivity budget, not an
empirical power calculation. Pilot worlds 2–3 and original climb shape are
disjoint from main worlds 200–207 and the changed climb profile. Main varies
duration by 0.5/1/1.5 and ambient by 263.15/313.15 K. Temperatures and timestamps
within a world are nested cases, not independent aircraft observations.

The [v2 main protocol](../experiments/main-v2-protocol.json) binds source files, cards,
reference missions, numerical tolerances and raw mission bytes. H1 is a
descriptive boundary-ranking endpoint. H2 is the sole inferential endpoint:
at least 2% conditional mass reduction without decreased feasible coverage.
H3 distinguishes conditional taxonomy from empirical compatibility. No outcome
exclusions, model calls, retries, paid resources or outcome-based stopping were
permitted. No surrogate is fitted. Held-out profiles check execution robustness,
not out-of-distribution accuracy against observations.

The [model reference](../docs/references/model.md) owns equations and semantics.
Linear shaft-demand segments use midpoint quadrature; the coolant ODE uses an
exact constant-interval solution. Storage mass retains usable fractions,
degradation, losses, reserves, tanks and insulation. Mass/volume accounting also
includes converter, electronics, motor, transmission, propulsor, controls,
wiring, pumps/compressors, buffer and cooling. Chemical LHV, stored electrical
energy, source-to-shaft efficiency and propulsive efficiency are separately named.

The fuel-cell buffer supplies its complete stored-energy contribution and is
not assumed charge-sustaining. Required buffer energy and power determine mass.
Deficient-capacity inputs report unmet stored energy/power; shaft delivery is
unknown in those unsupported delivery conditions. A required-sizing trajectory
is never claimed as physically delivered when constraints fail.

The common baseline uses matched correlated draws: storage and component power
density improve together while efficiency and specific cooling rejection worsen.
Tank allowance and cruise peak-to-average ratio also vary. The separately labeled
speculative scenario further improves density while penalizing efficiency and
cooling. These are sensitivity choices, not projections of simultaneously
available technologies. Ablations omit containment, thermal bookkeeping mass,
auxiliaries or buffer ramp transients one at a time. Removing mass bookkeeping
while retaining nominal physics intentionally creates an incomplete comparison.

## Results and denominators

The full immutable ledger is `results/main-v2/study.json.gz`; the analysis, all
frontiers, assumptions, break-even brackets, technology thresholds and paired
effects are in `results/main-v2/analysis.json`. `reports/main-v2-counts.csv` reproduces
all 34 arm denominators. Every arm has 96 scheduled and attempted profiles.

| Common baseline branch | Conditional | Infeasible | Scheduled |
|---|---:|---:|---:|
| Battery electric | 18 | 78 | 96 |
| Conventional combustion | 92 | 4 | 96 |
| Conditional SAF | 92 | 4 | 96 |
| Hydrogen fuel-cell electric | 48 | 48 | 96 |
| Conceptual hydrogen combustion | 72 | 24 | 96 |

In all 3,264 evaluations combined, installed mass is violated 1,022 times and installed
volume 260 times; some rows violate both. Two infeasible rows violate only
volume. No unsupported map domain, execution error or unattempted case appears
in this frozen in-domain matrix; dedicated rejection tests cover those inputs.

H1 has 480 pairwise mass-ranking reversals over 96 profiles when moving from
carrier-only to full installed mass. The endpoint includes infeasible sized
systems; it diagnoses boundary omission rather than a viable architecture winner.
Omitting hydrogen-combustion containment changes conditional cases from 72 to 96.
Omitting conventional/SAF thermal bookkeeping mass changes 92 to 96. These are
examples of optimistic accounting, not candidate aircraft improvements.

For H2, 48/96 profiles have both fixed and grid-feasible fuel-cell systems. They
come from eight light-aircraft synthetic groups; no regional fuel-cell system
passes the installation limits, so the conditional effect does not generalize
to that family. Equal-weight group means give 0.780517% reduction, with 2,000
seeded whole-group resamples giving 0–2.341550%. The 2% hypothesis is
**not supported**. Feasible coverage stays 48/96. H3 is **empirically inconclusive**:
the unchanged SAF engine is a conditional modeling assumption, not an observation
of engineering effort or evidence of current fuel compatibility.

Per-mission mass–source-energy frontiers retain all conditionally feasible,
nondominated branches; one deterministic example is `reports/main-v2-frontier.svg`.
No mass break-even crossing is demonstrated on adjacent jointly feasible
duration-grid endpoints for battery versus conventional or fuel-cell systems.
The tool reports that absence instead of extrapolating a crossover. Technology
thresholds remain available for every baseline sized system. In 126/480 baseline
rows, even zero containment mass could not meet the chosen total mass limit.
Required storage-specific-energy thresholds explicitly retain other parameters
and do not assert that the required technology exists.

Sensitivity associations are descriptive and family-normalized. Battery mass
has correlation 0.881 with prescribed cruise power fraction across 16 groups.
Conventional/SAF associations with the shared technology draw are strong, but
storage, efficiency, cooling and power density are correlated by construction:
their contributions cannot be independently causally identified from this design.
That identifiability limit is retained beside every coefficient.

## Verification and reproducibility

Twenty-eight T2 unit tests cover independent analytic energy/mass, all five
transient balance identities, reserves, gross versus usable storage, buffer
deficits, thermal/rating failures, invalid maps/units, extrapolation, complete
subsystem roles, ideal lossless behavior and bounded optimization.
Independent Decimal integration of 30,400 representative trajectory intervals
gives maximum normalized residual 2.602e-16; independent mass discrepancy is
2.701e-16. The exact shaft-power integral is also checked independently.
All 3,536 pilot/main sizing ledgers close their integrated identities; maximum
normalized global energy residual is 1.111e-14.

Across 160 matched branch/profile refinements at 30/15/7.5 seconds, maximum
source-energy difference relative to 7.5 seconds is 2.418e-5 (0.00242%), below
the frozen 1% numerical gate. Constant-demand analytic energy cases pass the
0.1% gate. These are numerical verification results, not physical accuracy.

FND-01 validates 45 envelopes, every one of the 34 linked result-arm bundles,
raw-byte hashes and three deliberately corrupted identity/hash/path cases.
Five component cards pass structural and semantic checks; the incomplete-role
fixture is rejected semantically. Matching jsonschema 4.24.0 and referencing
0.30.2 were reused read-only from an installed environment. Runtime remains
standard-library only. Exported system cards carry applicability and provenance
for future AE-01/02/05 consumers; no consumer is modified in this spec.

Main execution used 2.683 seconds wall time and 2.671 CPU seconds, with zero
provider calls and EUR 0 purchased spend. The complete repository artifacts
remain bounded; no environment, database, large build or dependency download
was created after the failed Storage Guard preflight. A gitless, network-denied
source check on another installed interpreter is recorded separately in
`docs/results/2026/11-04/source-export-v2.json`; it does not constitute a fresh install.

## Preserved v1 deviation

V1 used interval-average buffer power instead of the instantaneous upward
ramp-start peak. The light reference under-sized that rating by 14.052 kW. An
independent regression fails against original v1 source and passes on v0.1.1.
V2 freezes fresh pilot/main protocols and disjoint worlds after the correction.
`experiments/history/v1-source.tar.gz` preserves all original bound source,
inputs and outputs for historical replay, including v1's original paths.
The v2 source-export check also replays that archive. V1 files remain visible
for provenance; reproduce their linked exchange inside the original source
archive because current runtime/lock have advanced. No v1 outcome was edited.

## Conclusions and next evidence

The complete-boundary library and reproducible comparison report are usable
without a full aircraft project. The synthetic study supports H1 only as an
accounting sensitivity, rejects support for the preregistered H2 improvement
threshold and leaves H3 empirically inconclusive. Negative and infeasible
outcomes are part of the release, not removed from its denominator.

Next-fidelity work needs rights-cleared installed component maps, actual complete
reference-mission requirements, tank/feed and cooling installation data,
independent subsystem calibration/validation conditions, and aircraft mass/power
feedback. Fuel/engine selection must precede current fuel-standard applicability
checks. Human domain review is deferred by explicit user instruction. No physical
electrical, combustion or hydrogen experiment, certification submission, engine
modification, product readiness, lifecycle climate advantage or cost forecast
is included or implied.
