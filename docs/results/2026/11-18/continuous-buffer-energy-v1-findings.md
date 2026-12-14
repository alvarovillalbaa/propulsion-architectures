# Continuous ramp energy changes buffer-resource conclusions

The corrected continuous-dispatch study encloses all 18 registered synthetic
cases. Fifteen have at least one legacy energy value outside the new interval,
with the registered numerical guard. The legacy buffer installation is proven
insufficient for these modelled energy/power resources in nine cases; one is
sufficient and eight remain indeterminate. These are buffer-resource comparisons,
not full installation, coolant-temperature or aircraft decisions.

Seventeen energy-width diagnostics meet the registered 1% limit. The 60 s
reversal at FC fraction 1.0 retains a 1.4952% stored-buffer-energy width and is
**UNRESOLVED** at that precision. Its enclosing interval remains valid; neither
the resource cap nor the width threshold was retuned.

The [corrected successor](../../../../successors/continuous-buffer-energy-v1.0.1/README.md),
[derivation](../../../../successors/continuous-buffer-energy-v1.0.1/reference.md),
[protocol](../../../../successors/continuous-buffer-energy-v1.0.1/protocol.json),
[first corrected result](../../../../successors/continuous-buffer-energy-v1.0.1/results/study.json)
and [verification](continuous-buffer-energy-verification.json) are canonical.
The [18-row CSV](continuous-buffer-energy-cases.csv) and
[complete summary](continuous-buffer-energy-summary.json) retain every condition.

## A native-mission energy shortfall

For the unchanged native light example at FC fraction 0.4, the continuous stored
buffer withdrawal is enclosed by approximately 109.5615–109.5800 MJ, while the
legacy 30 s midpoint result is 109.5141 MJ. Its required buffer mass lies within
an outward-rounded 190.210–190.243 kg interval, compared with the legacy provided
190.129 kg (rounded display). The exact serialized lower bound exceeds the
provided mass, with the guard. This example exposes an energy-driven difference
in addition to the earlier power-only counterexample.

At native fractions 0.6 and 1.0, legacy stored buffer energy is also below the
continuous intervals. Peak power still dominates their mass requirement; this
does not establish a mass increase in those two cases. Across all profiles,
stored buffer energy is below its interval in six cases and overlaps in twelve.
Converter/carrier input is above the interval in ten, below it in three and
overlaps in five. Overlap supplies no proof that a legacy value is accurate.
There is no universal signed correction factor or new architecture ranking.

The falling-ramp cases retain the existing under-rating mechanism: maximum
initial demand occurs at the ramp endpoint excluded by a midpoint sample.
Rising ramps and state carried through reversals have different peak deficits.
The conditional required-mass interval includes both usable stored energy and
stored-side peak power; no fictitious recharge or external source fills a deficit.
The full native optimizer and its historical 96-profile comparisons are not
reselected or reissued here.

## Equations and exact coefficient boundary

The model keeps the native piecewise-linear drive and converter maps. DC demand
is a rational function of the prescribed shaft ramp. FC output is the maximal
response below demand/rating with bounded upward slew, instantaneous downward
curtailment and zero initial output. State carries across every partition and
segment, including reserve. Independent extrema of each map enclose the product
without assuming that their extrema occur at the same time.

Continuous lower/upper power bounds times interval duration enclose DC, FC,
converter input, stored buffer and carrier transfers. Shaft work uses its exact
linear-ramp integral. Waste heat includes drive/conversion/buffer/auxiliary loss;
carrier leakage/venting remains a separate source term. The balance is

```
carrier withdrawal + stored buffer withdrawal
    = shaft work + waste heat + carrier storage loss.
```

The bounds cover precise numerical equations with exact source binary64
coefficients and the native executed FC rating. They are not physical parameter
uncertainty intervals. Interval residual containment does not turn independently
attained extrema into a realized trajectory. The earlier midpoint ledgers still
close their own numerical energy balance; closure does not prove fidelity to
these continuous equations.

The old algorithm both replaces shaft ramps by midpoint demand and applies
converter efficiency to the average FC output. Those operations need not commute
with time integration. This study establishes the combined disagreement; it
does not quantitatively attribute each case's difference to a single mechanism.

The six profiles consist of the unchanged native light reference and five
authored diagnostics using the same native card. The latter are not transport
missions or additional empirical observations; their final segment carries the
schema-required reserve marker only. Three FC fractions and four fixed nested
partitions give 18 cases and 72 level rows. No constant-efficiency replacement
is used in the main calculation; such cards appear only in authored controls.

## Failed first version and bounded correction

The [original v1](../../../../successors/continuous-buffer-energy-v1/README.md)
retains 18 failed first rows. After calculating the bounds, its comparison
adapter requested `converter_input_J` from a native result that names the field
`carrier_input_J`. The [first-command receipt](continuous-buffer-energy-first-capture-command.json)
and frozen first result remain unchanged. These are adapter failures, not
18 physical infeasibility findings or accepted numerical certificates.

The [versioned deviation](../../../../successors/continuous-buffer-energy-v1.0.1/deviation.json)
maps that native field explicitly and adds a regression control. The numerical
kernels, inputs, meshes, equations and tolerances are byte-identical or unchanged
as applicable. Only eleven selected source files were copied, with no result or
audit-tree copy. The corrected source contract pins the original failed source,
freeze and output. Repeating the same cases supplies no new confirmation.
The [original replay](continuous-buffer-energy-original-failure-replay.json)
reproduces its exact FAIL bytes and expected exit 1; it is not promoted to PASS.

## Verification and remaining limits

- Thirteen corrected T2 controls pass on Python 3.12.14 and 3.11.16 before the
  corrected capture; the original twelve controls and first failure remain.
- The [rational audit](../../../../successors/continuous-buffer-energy-v1.0.1/results/independent.json)
  evaluates 156,060 exact-Fraction local cells with directed Decimal80
  accumulation, independently of the Decimal60 primary kernel. All 990 interval
  and 1,980 endpoint-containment checks pass, including all mesh intersections.
- The [exact readback summary](continuous-buffer-energy-summary.json) records
  558 rational predicates for reported ledger and required-mass algebra. This
  complements, rather than replaces, the full independently recomputed bounds.
- Four corrected study/audit replays reproduce exact bytes across
  [Python 3.12](continuous-buffer-energy-replay-3_12.json) and
  [Python 3.11](continuous-buffer-energy-replay-3_11.json).
- Four scoped [forgeries](continuous-buffer-energy-forgeries.json) are rejected
  for converter/mass containment, partition count and duplicate identity. Two
  [FND envelopes](continuous-buffer-energy-fnd.json) and three integrity probes
  pass; generic schema validation establishes no mechanics or physical validity.
- The [native checks](continuous-buffer-energy-native-checks.json) pass 28 tests,
  3,536 independent sizing-ledger checks, pilot/main replay, analysis,
  diagnostics/export consistency and 45 FND envelopes with 34 linked bundles.

The written bounding argument, source parser and Decimal/Fraction arithmetic
remain trusted; this is not a formally checked proof or independent experimental
replication. Native component values, storage specific energy/power, efficiency
maps and response law are invented. No empirical EN-02/NASA voltage fit is
transferred to this powertrain. Physical storage/FC maps, thermal-temperature
integration, complete installation reranking, aircraft load/mass feedback,
hydrogen feed and flight/control validity remain unresolved.

The original buffer-optimization hypothesis stays unsupported. Material,
thermochemical and other first outcomes retain their own boundaries. Storage
Guard reported 15.1 GiB free against 34 GiB required at this workstream's start.
Only bounded standard-library computation and existing runtimes were used;
no install, copied source export, fresh-install proof, branch, commit,
publication, infrastructure, recovered-laptop merge or physical operation follows.
