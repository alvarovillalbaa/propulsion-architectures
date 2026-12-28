# Nonlinear consistency of stationary torsion readouts

The [global image derivation](../../../../successors/modal-consistency-v1/reference.md)
now distinguishes uniqueness from existence. In the unchanged uniform stationary
rod/root-spring/root-inertia model, three exact readouts need not have a physical
solution. The [registered study](../../../../successors/modal-consistency-v1/protocol.json),
[first capture](../../../../successors/modal-consistency-v1/results/study.json)
and [independent audit](../../../../successors/modal-consistency-v1/results/audit.json)
retain all 35 exposed cases, 70 newly authored finite readout boxes and all
560 corners. No measured specimen or material parameter is inferred.

There are 451 physical corners: 140 exact source-scaling controls and 311 other
admitted readouts. Thirty corners violate the first-mode signature ceiling;
79 exceed the upper second-mode signature compatible with nonnegative root
inertia. No corner classification remains numerically unresolved.

| Finite vertex status | Count |
| --- | ---: |
| EXACT_SOURCE_SCALE_CONTROL | 140 |
| PHYSICAL_UNIQUE | 311 |
| NO_FIRST_SIGNATURE | 30 |
| NO_NONNEGATIVE_ROOT_INERTIA | 79 |

The continuous-box certificate admits all readings in 31 boxes. Thirty-four
boxes have at least one incompatible corner. Five have all corners admitted,
but their interiors remain unqualified by the conservative interval certificate.
**Every box contains its original physical source center.** None is declared
an empty physical parameter inverse set.

| Continuous box status | Count |
| --- | ---: |
| ALL_READOUTS_PHYSICAL_CERTIFIED | 31 |
| HAS_INCOMPATIBLE_CORNER | 34 |
| INTERIOR_NOT_CERTIFIED | 5 |

## Exact nonlinear readout image

With known rod geometry and polar mass mL, define static tip compliance C,
the correctly labelled first two angular frequencies, and dimensionless values

```
S = omega1^2*C*mL, T = omega2^2*C*mL, alpha = pi^2/4.
```

A positive-rigidity, positive-support, nonnegative-root-inertia triple exists
if and only if `0<S<alpha<T` and either `S<=1` or `T<=T0(S)`. For S>1,
the massless boundary is determined by

```
sigma(b)=b^2+b*cot(b)=S, 0<b<pi/2,
k0=b*tan(b),
b2*tan(b2)=k0, pi<b2<3pi/2,
T0(S)=(1+1/k0)*b2^2.
```

T=T0 admits zero root inertia. T=alpha is an unattained infinite-parameter
limit. Strict increase of sigma and the earlier fixed-pair decrease of the
second frequency prove the whole existence domain; they are not inferred from
the finite grid. The earlier uniqueness proof then gives exactly one physical
triple for each admitted readout. No monotonicity of T0 as a function of S is
assumed. These are shared written arguments, not a proof-assistant verification.

The [Bushra, Anwar and Asifa article](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105),
equation 41, supplies the spring/inertia torsional-bar context. Its abstract,
governing equation and equation 41 were inspected. No article measurement,
coefficient or inverse-domain result enters the new derivation.

## Complete support and readout-card denominators

Each row below contains all five source inertia ratios 0,1/16,1/4,1,4 at a
fixed source kappa and readout card. All values are counts. Exact source values
and wrapper hashes are in the [35-case table](modal-consistency-cases.csv),
every finite reading and status in the [560-vertex table](modal-consistency-vertices.csv),
and all continuous diagnostics in the [70-box table](modal-consistency-boxes.csv).

| Card | Source kappa | Vertices | Exact scale | Other physical | Incompatible | All-box certified | Incompatible corner | Interior open |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reciprocal-1e-4 | 1/10 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-4 | 1 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-4 | 10 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-4 | 100 | 40 | 10 | 27 | 3 | 1 | 1 | 3 |
| reciprocal-1e-4 | 1000 | 40 | 10 | 19 | 11 | 0 | 5 | 0 |
| reciprocal-1e-4 | 10000 | 40 | 10 | 10 | 20 | 0 | 5 | 0 |
| reciprocal-1e-4 | 1000000 | 40 | 10 | 10 | 20 | 0 | 5 | 0 |
| reciprocal-1e-6 | 1/10 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-6 | 1 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-6 | 10 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-6 | 100 | 40 | 10 | 27 | 3 | 4 | 1 | 0 |
| reciprocal-1e-6 | 1000 | 40 | 10 | 27 | 3 | 2 | 1 | 2 |
| reciprocal-1e-6 | 10000 | 40 | 10 | 19 | 11 | 0 | 5 | 0 |
| reciprocal-1e-6 | 1000000 | 40 | 10 | 10 | 20 | 0 | 5 | 0 |

For r=1.0001, the 280 corners retain 70 exact scales, 147 other physical
readouts, 20 first-signature refusals and 43 nonnegative-inertia refusals.
For r=1.000001 the corresponding counts are 70,164,10,36. The whole-box
counts are respectively 13/19/3 and 18/15/2 for certified/mixed-corner/interior-open.
The physical-corner totals are 217 and 234. These separately located vertices
do not establish a monotonicity theorem for corner counts or count physical
parameter triples.

The five unqualified interiors are:

| Source kappa | Source mu | Card |
| --- | --- | --- |
| 100 | 1/16 | reciprocal-1e-4 |
| 100 | 1/4 | reciprocal-1e-4 |
| 100 | 1 | reciprocal-1e-4 |
| 1000 | 1/16 | reciprocal-1e-6 |
| 1000 | 1/4 | reciprocal-1e-6 |

Their enclosing S/T rectangles and massless-boundary enclosures overlap the
decision boundary. This is failure of a sufficient interior certificate, not
a verified incompatible interior point or an unresolved corner. Independent
C/frequency correlations can make the enclosing rectangle conservative.

## Finite perturbations and worked obstructions

Each new coordinate (C,omega1 squared,omega2 squared) varies over [1/r,r]
times its source value. These boxes differ from the earlier differential-log
(C,omega1,omega2) boxes. Actual frequency factors are between r^-1/2 and
r^1/2. No instrument accuracy, confidence probability or sensor covariance is
assigned. The earlier 124 negative-inertia linear steps remain unchanged and
cannot be directly compared as if the new 109 refusals were their reclassification.

At the zero-inertia source boundary, taking Cfactor=r, omega1_squared_factor=1/r
and omega2_squared_factor=r preserves S exactly but multiplies T by r^2.
Since the original T equals T0(S), that finite reading exceeds the massless
upper boundary for every r>1. No nonnegative root inertia can explain it in
this model. This supplies an analytic example of existence failing under
arbitrarily small independent finite perturbations, without clipping a fitted
negative inertia or claiming physical measurement failure.

At source kappa=1000000, mu=0 with r=1.000001, signs (+,+,-) give a first
signature enclosed by
[2.46740356767343993110698145117812139946128005316307097140609,
2.46740356767343993110698349216855691019838350814920849632929].
Its lower endpoint exceeds the certified upper endpoint of pi^2/4, so even
the first-mode signature is incompatible. Near-rigid supports amplify the
distinction between a nominal exact solution and feasible perturbed readouts.

Two other corners per box are exact correlated controls. Cfactor multiplied by
each squared-frequency factor equals one; D and K scale by1/Cfactor while
kappa and mu are unchanged. They preserve the source dimensionless readouts
exactly and remain physical, including at zero inertia. These are mathematical
controls, not an assumed physical sensor-error covariance.

## Verification, preservation and next work

The primary uses the pinned directed Decimal60/Taylor/Machin arithmetic helper
without importing a prior scientific solver. The [182 boundary certificates](modal-consistency-boundaries.csv)
retain every first-root, support-ratio, second-root and T0 enclosure. A separate
Decimal160 audit imports neither the primary image/numeric module nor the old
interval kernel. It checks 140 parent modal endpoints, 364 massless signature
endpoints, 364 second-root endpoints, all 560 finite vertex decisions, 140
exact scale controls, 70 continuous-box diagnostics and 12 authored domain
controls. Source IO, the physical model and written continuum proofs are shared.

Twenty-four authored controls pass on Python 3.11 and 3.12. Four phase replays
reproduce exact first study/audit bytes. Twelve whole-report corruptions are
refused, including unproved-interior and empty-inverse promotions. Five
dimensionless FND artifacts refuse 15 structured payload, producer and unit
changes. All 847 CSV rows and 11,676 cells are checked against the retained
report. The [owner receipt](modal-consistency-verification.json) binds exact
outputs, runtime readbacks and preservation.

All 19 native checks pass: 28 tests per runtime, pilot/main replay, analysis,
diagnostics, export checks, full original verification and domain adapters.
The original verifier retains 272 pilot and 3264 main attempts, 3536 independent
sizing ledgers, 199/73 pilot and 2240/1024 main conditional/infeasible outcomes.
The original 45 FND envelopes, 34 linked arm bundles and three tamper rejections
pass. Source export/fresh installation remain unexecuted under the storage
reserve; no environments or dependencies were installed.

The 35 source spectra, 70 equal-two-readout alternatives, prior linear diagnostics,
physical boundary assumptions and every earlier failure remain unchanged.
All reported modal coordinates, signatures and relative parameter factors are
dimensionless. No absolute G, K, Jroot, full parameter uncertainty set, physical
error coverage, material calibration, spin/aeroelastic/strength/fatigue qualification,
hardware or operating authority follows.

Next: a separately registered correlation-aware interior certificate for the
five open boxes, followed by complete parameter-set bounds only under supported
geometry, mass, mode identity and metrology. Physical observations and model
discrepancy remain required before material or fixture inference. Recovered
laptop data remain unmerged pending provenance reconciliation.
