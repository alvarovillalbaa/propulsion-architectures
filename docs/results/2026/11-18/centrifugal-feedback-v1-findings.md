# Displaced-radius load and a consistent axial spin tangent

The [version1.0.2 successor](../../../../successors/centrifugal-feedback-v1.0.2/README.md)
retains radial extension in the centrifugal force and the negative axial
tangent obtained from the same rotating potential. Its
[derivation](../../../../successors/centrifugal-feedback-v1.0.2/reference.md)
states the small-normal-strain,reference-mass and constrained-coordinate
assumptions. Thirty-six new mathematical static states replace the inherited
reference-dead-load backgrounds within this successor. The old study remains
unchanged. All source conditions were exposed;there is no new observation,
fit,holdout or independent physical confirmation.

A two-component continuous contraction encloses all36 states. Its largest
uniform extension error is below4.308e-8 in u/L and largest pitch error below
8.358e-7rad. A separate bracketed-cubic RK4 shooting calculation checks the
states numerically. Constant-angle states also admit analytic rotating-rod
endpoint checks. The source scalar arithmetic,section and derivation remain
trusted;no independent formal checker is used.

At nonzero spin,the root tension increases relative to the prescribed
reference load. The largest relative-increase upper bound is below0.503%
overall and0.126% among the27 cases passing the inherited authored static
strain screen. All nine12,000RPM cases still fail that0.005 screen. These
are mathematical approximation screens,not material strength or operating
admission. Mean extension still cannot replace the peak local-strain check.

For central nu=1/3 and root pitch45degrees,the table uses exact rational
outward rounding. Strain is percent;extension and finite frequency change
are parts per million (ppm). The final frequency contrast concerns the
order12 serialized matrix against the matching parent matrix.

| Authored RPM | Tip u/L (ppm) | Root mean fiber strain (%) | Finite frequency change (ppm) | Static screen |
| --- | --- | --- | --- | --- |
| 0 | [0.000000, 0.000000] | [0.000000, 0.000000] | [-0.010000, 0.010001] | PASS |
| 1200 | [48.447069, 48.447920] | [0.007613, 0.007614] | [0.044001, 0.064002] | PASS |
| 6000 | [1212.396897, 1212.418211] | [0.190560, 0.190561] | [31.877508, 31.897510] | PASS |
| 12000 | [4865.968489, 4866.054614] | [0.765113, 0.765114] | [424.484957, 424.504966] | FAIL |

Young/Poincare and a pure-torsion trial give positive,broad continuum first-
frequency enclosures. They do **not** resolve a continuum frequency increase
against the parent. The finite comparisons give81 resolved increases and27
unresolved intervals across all108 matrices. At finest order,those counts
are27 and9. Every unresolved pair is at zero spin:the continuum operator
has exact zero change,but two quadrature resolutions serialize slightly
different matrices. Their finite ratio uncertainty is retained instead of
being replaced by a point identity. Both finite enclosures must contain the
analytic zero-spin root and the continuum axial gap must be positive.

Across the registered finite spaces,the largest relative-increase upper
bound is below533.503ppm overall and34.927ppm among static-screen passes.
These numbers exclude background,quadrature and spatial errors;they are
not continuum contrasts,physical uncertainty or an accuracy claim.
Four full roots and one massless-axial Schur root per space give540 indexed
finite enclosures. The new quasistatic operator is nonlocal;the old local
scalar projection is not silently assigned that meaning.

The numerical lineage retains two failed first outcomes:

- [Originalv1](../../../../successors/centrifugal-feedback-v1/results/independent.json)
  fails ten fixed1e-7 independent matrix-agreement gates. The
  [diagnostic](centrifugal-feedback-quadrature-diagnostic.json) isolates primary
  Simpson resolution using the same saved profiles and unchanged Gauss reference.
- [Version1.0.1](../../../../successors/centrifugal-feedback-v1.0.1/results/independent.json)
  refines Simpson512 to2048 and passes those gates,but fails27 literal matrix
  parity checks across nine zero-spin cases. The
  [zero-spin diagnostic](centrifugal-feedback-zero-spin-diagnostic.json) finds
  raw entry differences at most5.685e-14 while both finite enclosures contain
  the analytic root. Literal cross-resolution equality was the wrong check.
- [Version1.0.2](../../../../successors/centrifugal-feedback-v1.0.2/results/independent.json)
  corrects that verification scope and passes4,034 checks. Physical inputs,
  static profiles,Hessian and all numerical tolerances remain unchanged.
  Both failed versions stay failed. Their exact cross-runtime reproduction
  is evidence of those failures,not scientific acceptance.

Data and verification:

- [Static table](centrifugal-feedback-static.csv):36 enclosed states,static
  screens and broad continuum first-frequency bounds.
- [Finite comparisons](centrifugal-feedback-finite-spaces.csv):108 paired
  matrix contrasts and separate zero-spin continuum identity flags.
- [Finite spectra](centrifugal-feedback-spectra.csv):432 indexed numerical
  eigenpairs;no observed mode assignment or continuum point certification.
- [Rounded readback](centrifugal-feedback-rounded-findings.json) binds the
  table and exact maxima;the [summary](centrifugal-feedback-numerical-summary.json)
  binds all three CSV digests and complete denominators.
- [Development](../../../../successors/centrifugal-feedback-v1.0.2/development.json):
  24 distinct-fixture/unit controls pass in each existing3.12/3.11 runtime.
- [Exact readback](centrifugal-feedback-exact-readback.json):2,125 rational
  predicates check contraction/error,units,static screens,broad energy bounds,
  nesting and540 stored finite root enclosures. Integer inertia recomputation
  belongs to the frozen audit and replay,with1,188 evaluations.
- [Twelve scientific refusals](centrifugal-feedback-forgeries.json) rerun a selected
  nonlinear case with three spaces;the full36-case audit remains separate.
- [Final replay](centrifugal-feedback-replay.json),
  [original replay](centrifugal-feedback-v1-replay.json) and
  [intermediate replay](centrifugal-feedback-v1.0.1-replay.json) retain each
  version's first outcome and raw stage metadata.
- [Native verification](centrifugal-feedback-native-checks.json) preserves
  28 tests,3,536 sizing ledgers,pilot/main replay,analysis,diagnostics,export
  consistency and45 previous FND records. No source export is executed.
- [FND integrity](centrifugal-feedback-fnd.json) validates one new envelope
  and three tamper denials using existing3.12 dependencies only. It does
  not validate mathematics,physical accuracy or operation.

The [owner verification](centrifugal-feedback-verification.json) binds the
three frozen stages,their source closures and preservation. No earlier source,
first result,failed screen or replay failure is overwritten. AE-05 receives
no new nominal stress history,fatigue calibration,damage or life estimate.

Restrained warping/inertia,flap/lag/gyroscopic and aeroelastic coupling,root
compliance,damping,forced amplitudes,physical calibration,material/mode
identification,qualified strength/fatigue and full rotor stability remain
open. This is no flight or control authority. Storage Guard fails at21.5GiB
free versus34GiB required for large work;only bounded stdlib computation and
existing read-only runtimes are used. No installation,export,fresh-install
proof,branch,commit,push,PR,deployment or physical operation is created.

