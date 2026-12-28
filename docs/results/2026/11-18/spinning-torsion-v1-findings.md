# Static closure changes the isolated rotating-torsion frequency

The [spinning-torsion v1 successor](../../../../successors/spinning-torsion-v1/README.md)
adds the centrifugal moment of a rectangular section to the inherited
stationary Saint-Venant rod. It solves the finite-angle static equilibrium
before linearizing the first torsional frequency. All 36 authored cases pass
the independent audit's equilibrium and first-frequency enclosure gates.
The [derivation](../../../../successors/spinning-torsion-v1/reference.md)
defines the reduced energy and its explicit omissions. This is a study of
one isolated mechanical effect; it is not a complete spinning-blade model.

The source rectangle is 0.45 m long, 0.04 m chord and 0.006 m thick. Its partial
NASA E/density card and admitted 128-term J interval are inherited; G follows
from three **authored** isotropic nu values, 0.25, 1/3 and 0.4. Speeds of
0, 1,200, 6,000 and 12,000 RPM and root pitches 0, 45 and 90 degrees are
sensitivity coordinates, not qualified operating points. Repeated zero-spin
and constant-angle states are controls, not independent physical observations.

At central nu=1/3, the stationary frequency is about 486.604 Hz. The table
uses outward-rounded continuous-model enclosures. The last column compares
with an undeformed-pitch calculation using the same isolated spin term.
Elastic twist is relative to the prescribed root pitch. The constant end-angle
equilibria have exactly zero elastic twist in the model; the generic residual
estimator shown below conservatively encloses that zero.

| Authored RPM | Root pitch (degrees) | Tip elastic twist (degrees) | First frequency (Hz) | Change from stationary (%) | Change from frozen pitch (%) |
| --- | --- | --- | --- | --- | --- |
| 1200 | 0 | [-0.00001, 0.00001] | [486.99676, 486.99677] | [0.08071, 0.08072] | [-0.00001, 0.00001] |
| 1200 | 45 | [-0.05708, -0.05707] | [486.60467, 486.60468] | [0.00013, 0.00014] | [0.00013, 0.00014] |
| 1200 | 90 | [-0.00001, 0.00001] | [486.21091, 486.21092] | [-0.08079, -0.08078] | [-0.00001, 0.00001] |
| 6000 | 0 | [-0.00003, 0.00003] | [496.32988, 496.32989] | [1.99872, 1.99873] | [-0.00001, 0.00001] |
| 6000 | 45 | [-1.42567, -1.42561] | [487.02833, 487.02893] | [0.08720, 0.08733] | [0.08720, 0.08733] |
| 6000 | 90 | [-0.00003, 0.00003] | [476.67971, 476.67972] | [-2.03950, -2.03949] | [-0.00001, 0.00001] |
| 12000 | 0 | [-0.00011, 0.00011] | [524.42641, 524.42642] | [7.77272, 7.77273] | [-0.00001, 0.00001] |
| 12000 | 45 | [-5.62726, -5.62702] | [493.23064, 493.24057] | [1.36181, 1.36386] | [1.36181, 1.36386] |
| 12000 | 90 | [-0.00011, 0.00011] | [445.58258, 445.58259] | [-8.43015, -8.43014] | [-0.00001, 0.00001] |

Rotation therefore does not universally raise torsional frequency in this
model. At 45 degrees the undeformed orientation has zero linear section-spin
potential, but the equilibrium untwists. Using that deformed orientation gives
a nonzero frequency increase, about 1.36% at the highest authored speed.
The [36-row CSV](spinning-torsion-results.csv) retains all nu/speed/pitch
combinations, numerical estimates and unrounded interval endpoints.

The largest dimensionless spin coefficient eta is below 0.419, within the
registered eta<2 contraction domain. The audit proves a unique global
equilibrium of the reduced elastic energy and positive first torsional
eigenvalue in every case. It does not classify all higher-speed cases: outside
the contraction domain the method withholds its conclusion rather than
declaring instability or nonexistence. Positive torsional eigenvalues alone
do not establish complete rotor stability.

There are 72 primary Picard profile solutions at 64/128 cells, with RK4
shooting eigenvalue estimates. The reference integrates rational Green-kernel
weights, bounds the continuous fixed-point residual and propagates its tube
into the variable spin potential. Rayleigh/Temple bounds use a proved
second-eigenvalue lower bound; a separate initial-slope RK4 BVP is a numerical
control. The maximum proven uniform profile error is below 2.20e-6 radians.
The maximum relative frequency enclosure width is below 2.23e-5. These are
numerical bounds on this specified continuum model, not physical error bars.

Verification and provenance:

- [Frozen development controls](../../../../successors/spinning-torsion-v1/development.json):
  22 T1/T2 tests pass in both existing Python 3.12.14 and 3.11.16 runtimes,
  with distinct rod fixtures before fresh evaluation of registered conditions.
- [First independent audit](../../../../successors/spinning-torsion-v1/results/independent.json):
  762 checks and 36 admitted model cases, no errors. The new directed Decimal
  kernel, trigonometric remainders, derivation and admitted parent section
  remain trusted; no independent formal proof checker is claimed.
- [Exact readback](spinning-torsion-exact-readback.json): 667 rational checks
  cover 194 Green-kernel rows, error inequalities, Temple algebra and squared
  frequency endpoint identities. Its [initial harness failure](spinning-torsion-readback-harness-failure-01.json)
  preserves an incorrectly directed auxiliary lower-bound comparison; the
  corrected helper accounts for outward rounding and the min-max intersection.
  No frozen scientific file changed.
- [Negative controls](spinning-torsion-forgeries.json): twelve altered reports
  receive structured rejection. They cover one exposed nonlinear 45-degree,
  central-nu, 12,000 RPM case; the full 36-case baseline is audited separately.
- [Cross-runtime replay](spinning-torsion-replay.json): study and audit bytes
  reproduce exactly on Python 3.11.16 after capture in 3.12.14, preserving all
  17 stage files' hashes, sizes and string nanosecond timestamps.
- [Native checks](spinning-torsion-native-checks.json): 28 unit tests, 3,536
  sizing ledgers, pilot/main replay, analysis, diagnostics, export consistency
  and 45 legacy FND envelopes pass. The buffer hypothesis remains unsupported.
- [New FND envelope](spinning-torsion-fnd.json): one audit-payload envelope
  and three tamper denials pass with existing 3.12 dependencies. This checks
  artifact structure/integrity, not mechanics. No 3.11 FND execution is claimed.

The [freeze](../../../../successors/spinning-torsion-v1/freeze.json) binds
12 new source files; the [source contract](../../../../successors/spinning-torsion-v1/source-contract.json)
pins 148 inherited files. The [owner receipt](spinning-torsion-verification.json)
binds the evidence and preservation checks. The earlier stationary observable,
shared-geometry inverse results, first failures and all other owner work retain
their original scope. AE-05 receives no new stress history or fatigue calibration.

The model omits axial extension, tension-twist coupling, nonlinear elastic
rigidity, restrained warping/inertia, flap/lag/gyroscopic coupling, root
compliance, aerodynamic loads and damping. Their real contributions are not
shown negligible. There are no measured rotational frequencies or material
properties, metrology, physical confidence intervals, strength/fatigue allowance,
resonance-forcing conclusions or hardware/flight authority. A coupled model
and independent measurements remain necessary before rotor interpretation.

Storage Guard fails at 22.6 GiB free versus 34 GiB required for large work.
Only bounded stdlib computation and existing read-only runtimes were used.
No environment, dependency, source export, fresh installation, branch, commit,
push, PR, deployment or physical operation is created.
