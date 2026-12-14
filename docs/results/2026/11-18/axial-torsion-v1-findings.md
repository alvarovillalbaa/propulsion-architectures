# Axial inertia adds a bounded first-frequency reduction

The [axial-torsion successor](../../../../successors/axial-torsion-v1/README.md)
restores axial kinetic energy in the inherited reference-dead-load model.
Its two linear dynamic fields are axial displacement and torsion around the
same 36 admitted mathematical static equilibria. No static state is solved
again, and no new observation, fit or physical operating point is introduced.
The [derivation](../../../../successors/axial-torsion-v1/reference.md) gives
the uneliminated Hessian, mass normalization and continuum comparison proof.

The first coupled frequency cannot exceed the parent's first scalar frequency
under the checked axial-gap conditions. Twenty-seven cases have exact equality
because their coupling vanishes. The other nine have **strict continuum
softening**, although the proof does not assign a resolved numerical distance
from equality. The maximum relative reduction is below 57.852 parts per million
(ppm) over all 36 cases. Among the 27 cases that pass the inherited authored
static strain screen, it is below 2.790 ppm. These are conditional model bounds,
not physical uncertainty, an accuracy claim or permission to omit real mechanics.

The two groups of 27 are different classifications: exact equality concerns
coupling, while static admission concerns strain. The nine static strain
failures at 12,000 RPM remain failed. No new dynamic admission is inferred
from the 27 static passes, and modal normalization supplies no actual load
amplitude, stress or fatigue exposure.

For central nu=1/3 and root pitch 45 degrees, the table compares the continuum
loss bound with the finest finite dynamic/Schur comparison. A ppm is 1e-6
of frequency. The second interval concerns serialized finite matrices only;
it is not a numerical estimate with certified continuum spatial error.

| Authored RPM | Continuum reduction upper (ppm) | Finite order12 paired reduction (ppm) | Finite resolution | Inherited static screen |
| --- | --- | --- | --- | --- |
| 0 | 0.000000 | [0.000000, 0.000000] | EXACT_ZERO_COUPLING | PASS |
| 1200 | 0.003704 | [0.000000, 0.010683] | NUMERICALLY_UNRESOLVED | PASS |
| 6000 | 2.522569 | [0.371732, 0.391733] | RESOLVED_FINITE_SOFTENING | PASS |
| 12000 | 51.756476 | [4.409641, 4.429642] | RESOLVED_FINITE_SOFTENING | FAIL |

The continuum theorem relates the full two-field problem to the continuum
parent. Each finite comparison uses its own massless axial Schur pencil in
the same coordinates. The separately projected scalar operator need not equal
that finite Schur complement because the massless axial displacement may lie
outside the finite axial space. Its projection gap is retained explicitly.
This distinction prevents spatial truncation from being assigned to inertia.

Three nested sine spaces of orders 4, 8 and 12 per field produce 108 coupled
matrices. Their four lowest eigenpairs give 432 finite spectral rows with
numerical axial mass fractions. Another 108 massless Schur roots and 108
projected scalar roots are checked, for 648 finite root enclosures in total.
Exact integer inertia is evaluated 1,404 times, including positive-definiteness
and indexed endpoint checks. These certify the serialized pencils, excluding
quadrature, inherited background and spatial errors. Higher continuum point
eigenfrequencies and physical mode assignment remain unverified.

Across all spaces, there are 81 exact zero-coupling comparisons, 18 resolved
finite softenings and nine numerically unresolved comparisons. At the finest
space those counts are 27, six and three, respectively. All unresolved cases
are the three authored nu values at 1,200 RPM and 45 degrees. They are retained
without widening the fixed eigenvalue radius or turning an unresolved magnitude
into equality. The continuum strictness argument is separate.

The primary route uses block/Simpson construction and numerical Jacobi roots.
The reference reconstructs the finest matrix using Gauss integration, bracketed
cubic inversion and outer products of the unexpanded Hessian square. Maximum
scaled full/scalar matrix gaps are below 6.09e-10. This is a numerical control,
not interval quadrature or independent physical validation. The continuum
ratio proof uses the positive axial resolvent and admitted parent static bounds,
with its own checked coercivity and axial spectral gap. The inherited scalar
arithmetic, section model and derivation remain trusted; no formal checker is used.

Data and verification:

- [Continuum table](axial-torsion-continuum.csv): 36 conditional ratio/first-
  frequency enclosures, strictness, zero-coupling controls and static screens.
- [Finite-space table](axial-torsion-finite-spaces.csv): 108 dynamic/Schur/scalar
  root comparisons, including the explicit scalar projection gap.
- [Finite spectra](axial-torsion-spectra.csv): 432 indexed finite eigenpairs,
  numerical frequencies and mass fractions; no observed mode assignment.
- [Development controls](../../../../successors/axial-torsion-v1/development.json):
  25 T1/T2 tests pass in each existing Python 3.12.14 and 3.11.16 runtime.
  Controls use exact integer/energy identities and distinct two-field rods.
- [Frozen audit](../../../../successors/axial-torsion-v1/results/independent.json):
  4,239 checks, 36 accepted continuum first-ratio conditions, 27 exact equality
  cases and nine strict softening cases, with no errors.
- [Exact readback](axial-torsion-exact-readback.json): 1,856 rational checks
  cover theorem inequalities, mass/time units, nesting and all 648 stored root
  enclosures. Integer inertia recomputation belongs to the audit/replay.
- [Negative controls](axial-torsion-forgeries.json): twelve altered reports
  receive structured rejection on an exposed nonlinear central-nu case with
  all three spaces. The complete 36-case audit remains separate.
- [Cross-runtime replay](axial-torsion-replay.json): study and audit bytes
  reproduce exactly across 3.12/3.11, preserving all 17 stage files' hashes,
  sizes and string nanosecond timestamps.
- [Native verification](axial-torsion-native-checks.json): 28 tests, 3,536
  sizing ledgers, pilot/main replay, analysis, diagnostics, export consistency
  and 45 previous FND records pass. Earlier unsupported hypotheses stay unchanged.
- [New FND envelope](axial-torsion-fnd.json): one audit artifact and three
  tamper denials pass using existing 3.12 dependencies. This checks raw integrity
  and structure, not mathematical validity, physics or operating admission.

The [freeze](../../../../successors/axial-torsion-v1/freeze.json) binds 12 new
local files; the [source contract](../../../../successors/axial-torsion-v1/source-contract.json)
pins 199 reused files. The [owner verification](axial-torsion-verification.json)
records preservation and live readback. Both earlier prestressed versions,
their original replay failure and all prior source/first outcomes remain intact.
Reusing their equilibria/proofs is not independent confirmation.

The reference load remains a prescribed dead load. Displacement feedback and
its axial centrifugal stiffness are absent, as are restrained warping/inertia,
flap/lag/gyroscopic and aeroelastic coupling, root compliance and damping.
There is no forced response, physical calibration, material identification,
qualified strength/fatigue, full rotor stability or flight/control authority.
Existing AE-05 histories receive no new dynamic stress or fatigue calibration.

Storage Guard fails at 21.7 GiB free versus 34 GiB required for large work.
Only bounded stdlib computation and existing read-only runtimes are used.
No installation, source export, fresh-installation proof, branch, commit,
push, PR, deployment or physical operation is created.
