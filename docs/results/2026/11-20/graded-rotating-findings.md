# Graded refinement closes the numerical endpoint-width gap

Date: 2026-11-20. Version `ae03/graded-rotating/1.0.0`.

The [first result](../../../../successors/graded-rotating-v1/results/study.json)
resolves all 151 unresolved endpoint-width diagnostics from the
[parent outcome](../../../../successors/rotating-extrema-v1/results/study.json).
All 228 available final minimum/maximum enclosures now meet the inherited 1%
relative-width target. The largest width is exactly 151253632/15671231449,
approximately 0.9652%. This is numerical resolution of the same fixed-geometry
static operator. It supplies zero new physical measurements or uncertainty bounds.
The earlier 151 unresolved results remain unchanged in their frozen stage.

All eight authored source cases, 40 load classes and 120 case/cap/speed views
remain: 114 computed views and six infeasible cap/moment views. The three original
outside-domain cases (`thin_outer_half`, `outside_slenderness`,
`outside_small_deformation`) keep their labels and participate in the stopping
rule. Numerical narrowing does not admit them into a physical blade domain.

## Refinement and audit

The [frozen protocol](../../../../successors/graded-rotating-v1/protocol.json)
uses the exact section coordinate x=a+(b-a)(2t−t²), t=j/n, with registered
n=128,256,512,1024. This clusters cells outboard while preserving exact nesting
when n doubles. Five geometry/stiffness/mass cards at two nonzero speeds give ten
adaptive chains. Each stops at the first level where every available class
endpoint meets the target: seven at 256, two at 512 and one at 1024. All 180
trial rows are retained. Infeasible classes remain explicit records.

The old uniform64 and first graded128 grids need not nest as potentials. Each
new published bound intersects the new padded candidate, the parent interval
and all earlier graded intervals. The [derivation](../../../../successors/graded-rotating-v1/derivation.md)
explains the step-tension comparison and the [deviation](../../../../successors/graded-rotating-v1/deviation.md)
records that the grid/stopping design follows exposed parent outcomes. These
are exploratory refinements of reused cases, without fresh holdout specimens.

The [audit](../../../../successors/graded-rotating-v1/results/audit.json) separately
constructs graded coordinates and outboard-mass tension, eliminates from the tip,
and checks complete membership, exact intersections and first eligible stops.
It checks 24 paired operators / 48 step BVPs, 15,408 node enclosures and 420
endpoint enclosures, including retained intermediate trials and zero-speed
values. Ten old continuum comparisons are reused under the stated 50 N
normalization. Primary and auditor explicitly share hash-pinned inherited
directed arithmetic, analytic layer/moment primitives and numerical APIs. This
is neither an independent arithmetic library nor a formal proof checker.

The [catalogue](../../../../successors/graded-rotating-v1/results/operators.json)
binds all 24 payloads individually: 7,761,851 canonical bytes and 2,042,207 gzip
bytes. Each container, canonical hash, length, identity, unit role and report
link is checked. A hash of the catalogue alone is not claimed to validate those
payloads. No earlier source tree or history is copied.

## Worked same-model example

For the uniform source and uncapped nonnegative aerodynamic densities, the sharp
relaxed minimum and maximum tip-deflection enclosures are shown below. Decimal
presentation rounds outwards; exact rational intervals remain in the result.
Uncapped density extrema are limits, not attained ordinary-density loads.

| RPM | Selected mesh | Minimum (mm) | Maximum (mm) |
| --- | --- | --- | --- |
| 0 | exact analytic | [9.416852, 9.416853] | [15.066964, 15.066965] |
| 1500 | 256 | [3.738930, 3.759764] | [6.227035, 6.266347] |
| 3000 | 256 | [1.298378, 1.307503] | [2.326457, 2.348653] |

Absolute response falls with spin while the uniform model's maximum/minimum
shape ratio rises. Across all 120 retained speed contrasts there are 63 increase,
12 decrease, 36 exact equality, three unresolved ratio orders and six infeasible
views. Refinement resolves 26 of the parent's 29 indeterminate ratio orders;
every prior certified order is preserved. All 12 decreases remain in the
outside-domain `thin_outer_half` source case. A ratio trend is not a material
ranking or a physical rotor-performance claim.

The fixed M is the original external aerodynamic first moment ∫s q(s) ds;
the body load stays fixed. Elastic root bending also includes centrifugal
restoring and is a different observation. Unit-adjoint slope nodes have units
1/N, tip influence m/N and loaded endpoint results m. The inherited finite pi
token defines the same numerical model, without physical RPM/pi uncertainty.
See the unchanged [moment boundary](rotating-extrema-moment-boundary.md).

## Verification and remaining boundary

The [verification](graded-rotating-verification.json) binds the first outcomes,
20 focused controls per runtime, four exact study/audit replays on existing
Python 3.11/3.12 runtimes, 12 actual-domain corruptions refused, seven derived
FND artifacts with 21 generic and three transitive-graph tamper refusals, and
788 CSV rows / 10,296 cells read back. The negative runner reopens the pinned
accepted positive audit; it does not claim another full positive solve there.
Native accounting checks remain separate from this successor's numerical proof.

FND transport initially could not import `jsonschema` in Python 3.11; the
[preflight record](graded-rotating-transport-preflight.json) preserves that
failure. The already available Python 3.12 environment supplies the validator;
no environment or dependency was installed. Numerical replay needs only stdlib.

Three ratio orders remain unresolved. Actual radial-load/cap measurements,
geometry/material metrology, installed-domain validation, aerodynamic feedback,
extension-dependent tension, twist, shear, dynamics, retention and qualified
strength/fatigue/flutter remain open. No physical rotor, native/consumer,
aircraft, hardware, publication or operating authority is granted. Source export
and fresh installation remain storage-gated. Recovered laptop data has not been
inspected or merged; versioned source/artifact identities support later comparison.
