# Certified rotating endpoint values, with a retained numerical-width limit

2026-11-20. Owner AE03. Version `ae03/rotating-extrema/1.0.0`.

The [successor](../../../../successors/rotating-extrema-v1/README.md) evaluates
the rotating displacement extrema left open by the previous theorem. It retains
all eight authored source cases and 40 load classes at 0, 1500 and 3000 RPM. Force and
moment constraints use the prescribed **external load first moment** about the
root; the [boundary clarification](rotating-extrema-moment-boundary.md) explains
its relationship to elastic root reaction under centrifugal restoring forces.
The body load stays fixed across candidate aerodynamic shapes.

Exact lower/upper step-tension operators bracket the continuously varying
centrifugal tension. Positive-series interval layer condensation and continuous
analytic integrals enclose each known extremizing load form. The
[derivation](../../../../successors/rotating-extrema-v1/derivation.md) supplies
the comparison and tail arguments. Neither sampled quadrature nor mesh
differences are used as a continuum-error bound. The inherited finite pi token
defines the same numerical model as the older continuum references.

All **280 score rows** remain, including 16, 32 and 64 subdivisions per original
section at both nonzero speeds. The 120 final views retain 114 computed endpoint
pairs and six cap/moment incompatibilities. Across all refinements there are
266 computed pairs and 14 incompatibilities. Three original outside-domain cases
remain, and newly varied shapes receive no physical-domain qualification.
Exact geometry equality permits 30 distinct operator pairs and 60 step BVPs without
merging case loads or claiming independent specimens.

The registered 1% relative-width diagnostic remains **unresolved for 151 of 228
final endpoints**. The 77 within-target endpoints comprise 76 exact zero-speed
endpoints and one nonzero-speed endpoint: the minimum of the uncapped
`thin_outer_half` class at 1500 RPM, retaining its outside-domain label.
This first numerical stage therefore
establishes valid enclosures while leaving most requested numerical resolution
open. No failed width is dropped or relabelled as physical feasibility.

For the unchanged authored `uniform` case with no finite density cap, the sharp
ordinary-density limits are enclosed as follows. These are numerical bounds of
the stated operator, with no physical measurement uncertainty attached.

| RPM | Minimum-limit enclosure (mm) | Maximum-limit enclosure (mm) |
|---:|---|---|
| 0 | [9.416852, 9.416853] | [15.066964, 15.066965] |
| 1500 | [3.708939, 3.790994] | [6.160698, 6.335030] |
| 3000 | [1.286777, 1.319897] | [2.286069, 2.391429] |

Both responses fall with speed, while the maximum/minimum shape ratio is
certifiably larger at 1500 than 0 RPM, at 3000 than 1500 RPM, and at 3000 than 0 RPM. Centrifugal
stiffening therefore reduces absolute response without universally reducing
relative ambiguity from unknown radial loading. This is a conditional model
finding, not a material ranking. Across all 120 class/speed-pair ratio comparisons,
37 increase, 12 decrease, 36 are exact equalities, 29 remain numerically unresolved
and six are infeasible. All twelve certified decreases belong to
`thin_outer_half`, which retains its original outside-domain label. A unique
load class has exact ratio 1 by structure rather than an inflated interval
quotient. Uncapped atomic extremizers remain relaxed limits, not attained
ordinary-density witnesses.

Verification completed:

- 23 T1/T2 controls per existing Python 3.11.16 and 3.12.14 runtime, including
  closed zero/constant-tension values, opposite elimination, context isolation
  and positive-series/layer identities.
- Four exact study/audit replays. The canonical operator tape retains 1,301,123
  bytes, separately hashing canonical bytes and the original gzip container.
- Separate Decimal-token source parsing, direct outboard-mass grid assembly,
  cap-load reconstruction and right-to-left interval elimination verify all
  532 computed endpoints, 2,748 retained nodes with overlap/flux checks and 14 old continuum
  comparisons. Directed arithmetic and analytic layer/moment primitives are
  explicitly shared; no independent arithmetic library or formal proof checker.
- Twelve complete-report/tape corruptions are refused. All 654 CSV rows and
  7,696 cells are read back, preserving refused classes and unresolved widths.
- Seven derived FND artifacts and 21 unit/payload/producer tamper refusals pass;
  no measured dataset or physical equipment admission is issued.
- Ten native commands pass, preserving 28 units per runtime, 3,536 sizing ledgers,
  30,400 Decimal interval diagnostics, 45 FND envelopes and the eight-case spanwise
  diagnostic. Old first outcomes, uncertainties and failures remain unchanged.

Freeze SHA256:
`04b21395f9252bc3b2c2b9984889854ed54114059db07f0ba60ede53308d153a`.
[Study](../../../../successors/rotating-extrema-v1/results/study.json) SHA256:
`1c9ba5cf0d63487cdd574cc8e9a2aacfa8bb55483fa6695e49bd94a305d771bb`.
[Audit](../../../../successors/rotating-extrema-v1/results/audit.json) SHA256:
`84404610506e0810afaacd11495916b3a10778253bafcc9be7487b16f42b97d4`.
The [owner verification](rotating-extrema-verification.json) and
[workspace verification](../../../../../docs/results/2026/11-20/rotating-extrema-verification.json)
bind all source evidence, records and preservation checks.

Next: a separately frozen refinement to sharpen the 151 unresolved numerical
endpoint widths, preserving this first stage. Independent radial loads/caps,
geometry/material metrology and applicable installed conditions remain required
for physical use. Aerodynamic feedback, extension-dependent tension, twist,
shear, dynamics, retention, qualified strength, stress concentrations, fatigue
and flutter remain outside. No actual rotor, native/consumer, aircraft,
hardware, publication, operating authority or recovered-laptop merge. No
environment was installed; source export/fresh installation remain storage-gated.
The global portfolio goal stays active.
