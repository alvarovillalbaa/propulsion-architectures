# Correlated modal boxes: five interiors resolved

The [successor protocol](../../../../successors/modal-box-interior-v1/protocol.json)
and [derivation](../../../../successors/modal-box-interior-v1/reference.md)
preserve all 70 exposed readout boxes and 560 earlier corner decisions. The
[first capture](../../../../successors/modal-box-interior-v1/results/study.json)
and [new-arithmetic audit](../../../../successors/modal-box-interior-v1/results/audit.json)
certify the five previously unqualified interiors. The complete result is now
36 boxes with every reading admitted by the stated model and 34 boxes with an
incompatible corner; no source-box classification remains unresolved.

The parent still records its original 31 certified, 34 mixed-corner and five
unqualified outcomes. No parent source, readout, perturbation factor or first
outcome is changed. This is a stronger successor certificate for the same
exposed model cases, not independent physical confirmation.

| Whole-box classification | Parent | Successor |
| --- | ---: | ---: |
| ALL_READOUTS_PHYSICAL_CERTIFIED | 31 | 36 |
| HAS_INCOMPATIBLE_CORNER | 34 | 34 |
| INTERIOR_NOT_CERTIFIED | 5 | 0 |

Every source box includes its physical source center. An incompatible corner
does not make the inverse set empty. Universal consistency means that for each
reading there exists an admissible parameter triple, which can differ between
readings. It does not assert one triple reproduces all readings, compute the
full parameter set or provide a physical confidence region.

## The five completed certificates

Let Rsource=omega2 squared/omega1 squared. On the worst second-frequency face,
the full attainable ratio interval runs from Rsource to Rsource*r squared.
The common compliance multiplier cancels exactly. The following outward brackets
enclose that upper ratio endpoint. All five lie strictly below9.

| Source kappa | Source mu | Card | Upper ratio endpoint, outward |
| --- | --- | --- | --- |
| 100 | 1/16 | reciprocal-1e-4 | [8.999732406084, 8.999732406085] |
| 100 | 1/4 | reciprocal-1e-4 | [8.992782453646, 8.992782453647] |
| 100 | 1 | reciprocal-1e-4 | [8.957384899493, 8.957384899494] |
| 1000 | 1/16 | reciprocal-1e-6 | [8.999995944456, 8.999995944457] |
| 1000 | 1/4 | reciprocal-1e-6 | [8.999929013176, 8.999929013177] |

For the massless boundary, the second-to-first squared-frequency ratio is
strictly greater than9 at every finite support. Thus an observed ratio at
most9 cannot violate that massless upper constraint once the first-signature
ceiling and second-signature floor hold. Those spectral extrema occur at
corners and are checked throughout each box. This simple part of the theorem
already resolves the five cases; the general critical-point argument below
also handles ratios above9.

The earlier independent S/T rectangles discarded their shared compliance
factor and therefore supplied only conservative failures to certify. The
new result identifies that loss of correlation, not a change in material
parameters or improved physical measurements.

## The general criterion and its critical point

In normalized coordinates c=mL*C*omega_ref squared,p=omega1 squared/omega_ref
squared,q=omega2 squared/omega_ref squared, the modal signatures are S=c*p
and T=c*q. For the massless boundary, with lambda_i=beta_i squared and
B0=k(k+1),

```
lambda_i' = 2*lambda_i/(B0+lambda_i),
R0=lambda2/lambda1 decreases from infinity to9,
B=(1+1/k)*lambda2,
B' = lambda2/k^2 * (B0-lambda2)/(B0+lambda2).
```

B has a unique strict minimum at B0=lambda2. Its critical second mode solves
`beta*tan(beta)=(sqrt(1+4beta^2)-1)/2` between pi and 5pi/4. The critical
support k*,ratio R* and second signature T* have these outward numerical
enclosures; all are dimensionless and are correlated definitions of one point.

| Critical quantity | Outward enclosure |
| --- | --- |
| beta1 | [1.224600983237, 1.224600983238] |
| beta2 | [3.862625918468, 3.862625918469] |
| kappa | [3.394852883746, 3.394852883747] |
| lambda1 | [1.499647568147, 1.499647568148] |
| lambda2 | [14.919878986027, 14.919878986028] |
| S | [1.941389116161, 1.941389116162] |
| T | [19.314731869773, 19.314731869774] |
| ratio | [9.948923535721, 9.948923535722] |

For positive boxes with admitted corners, the largest allowed compliance is
nonincreasing in q, so q_high is worst. On that face its only possible interior
minimum occurs at R=q/p=R*. The transition at R=9 is a local maximum. Corners
therefore suffice if R* lies outside the attainable q_high-face ratios. If R*
lies inside, the additional necessary and sufficient condition is
`c_high*q_high<=T*`. If it fails, p=q_high/R* supplies an attained incompatible
reading. This is a continuum argument, not dense sampling or a linear inverse.

For the 36 admitted source boxes, 14 use the above-critical-ratio side and
22 use the below-critical-ratio side. All 34 incompatible-corner boxes retain
their original 109 bad corner IDs. The old 451 physical corner decisions and
109 refusals are inherited and rechecked; they are not new observations.

## A constructive failure of corners alone

A separately authored one-dimensional box fixes q=1 and
c=85273677117/4294967296, enclosed by [19.854325129883, 19.854325129884]. Its
p endpoints come from the exposed massless support cases k=1 and k=10.
Both endpoints are physical because c is below their respective massless
ceilings. At the strictly interior p=1/R*, c exceeds T*, so the reading is
incompatible with nonnegative root inertia. The spectral ceiling and floor
remain satisfied. The defining source kappas identify the massless ratio
references, not inferred parameter values for the compatible endpoint solutions.

| Point | Normalized p, outward | Exact-model status |
| --- | --- | --- |
| left_endpoint | [0.063074784784, 0.063074784785] | PHYSICAL_UNIQUE |
| critical_interior | [0.100513386841, 0.100513386842] | NO_NONNEGATIVE_ROOT_INERTIA |
| right_endpoint | [0.110122852160, 0.110122852161] | PHYSICAL_UNIQUE |

The critical T* upper bound is below c, and c is below both endpoint ceiling
lower bounds. The p* enclosure lies strictly between the endpoint enclosures.
These strict inequalities certify the counterexample and constructively show
that the readout image is not convex. They do not claim that a source box has
an incompatible interior. This authored example is separate from the 70 source
boxes and supplies no physical measurement or held-out validation.

All displayed intervals enclose mathematical point values or numerical
certificate quantities. In particular, the three point enclosures are not
small physical uncertainty boxes whose entire contents were classified.

## Complete support/card comparison

All [70 box records](modal-box-interior-boxes.csv), [eight critical enclosures](modal-box-interior-critical.csv),
[three counterexample points](modal-box-interior-counterexample.csv) and
[14 strata](modal-box-interior-strata.csv) remain. Each stratum includes all
five source inertia ratios. The source cards still use the same reciprocal
finite factors in C,omega1 squared,omega2 squared; these are not the old
differential-log error boxes or calibrated measurement coverage.

| Card | Source kappa | Boxes | Parent certified | Parent open | New certified | Mixed corner | Other | Bad corner IDs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| reciprocal-1e-4 | 1/10 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-4 | 1 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-4 | 10 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-4 | 100 | 5 | 1 | 3 | 4 | 1 | 0 | 3 |
| reciprocal-1e-4 | 1000 | 5 | 0 | 0 | 0 | 5 | 0 | 11 |
| reciprocal-1e-4 | 10000 | 5 | 0 | 0 | 0 | 5 | 0 | 20 |
| reciprocal-1e-4 | 1000000 | 5 | 0 | 0 | 0 | 5 | 0 | 20 |
| reciprocal-1e-6 | 1/10 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-6 | 1 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-6 | 10 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-6 | 100 | 5 | 4 | 0 | 4 | 1 | 0 | 3 |
| reciprocal-1e-6 | 1000 | 5 | 2 | 2 | 4 | 1 | 0 | 3 |
| reciprocal-1e-6 | 10000 | 5 | 0 | 0 | 0 | 5 | 0 | 11 |
| reciprocal-1e-6 | 1000000 | 5 | 0 | 0 | 0 | 5 | 0 | 20 |

## Verification, provenance and remaining limits

Both new paths explicitly reuse the immutable parent independent auditor to
reopen its complete 560-corner/182-boundary premises and reproduce its exact
receipt. This legacy verification is shared, not newly independent. For the
new numerical work, a separate Decimal180 implementation refines both critical
roots and checks four endpoint signs, 490 source-derived interval enclosures,
all 70 decisions and the authored counterexample. The primary uses the pinned
directed Decimal60/Taylor/Machin arithmetic helper. The continuum proof is
shared; no proof assistant or second scientific assessor is claimed.

Twenty-four authored controls pass per Python 3.11/3.12 runtime. Four exact
phase replays pass; 12 complete-report corruptions and 15 structured FND payload,
producer and normalized-unit changes are refused across five artifacts.
All 95 CSV rows/1822 cells are matched. The [owner receipt](modal-box-interior-verification.json)
records hashes, runtime readbacks and preservation. The 19 native checks retain
28 tests per runtime, 3536 independent sizing ledgers, 45 FND envelopes, 34 linked
arm bundles and all original conditional/infeasible outcomes.

The original start snapshot observed four task-created files while its yielded
inventory was still completing. The [reconciliation record](../../../../../docs/results/2026/11-19/modal-box-interior-start-reconciliation.json)
preserves that first receipt and excludes exactly those four new paths from
legacy-owner preservation comparisons. All four are bound in the new freeze;
no prior source or first outcome changed. Future starts await terminal
completion before creating task files.

The [article context](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105)
remains the parent spring/inertia dispersion relation; its equation 41 was
reopened. No article measurement, coefficient or box theorem was imported.
All scientific readouts remain exposed authored model outputs. No physical
G, K, Jroot, metrology coverage, complete parameter inverse set, spinning-rotor,
aeroelastic, strength/fatigue qualification, hardware or operating authority is
established. Source export/fresh installation remain storage-gated; no dependency
or environment was installed. Recovered-laptop data remain unmerged.

Next: parameter-set bounds with independently supported geometry, mass, mode
identity and measurement error, followed by physical observations and model
discrepancy checks. Closing these readout-consistency gaps does not close those
material and experimental requirements or the wider research objective.
