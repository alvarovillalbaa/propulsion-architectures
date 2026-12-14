# Prestress changes torsion while nine cases fail the strain screen

The [prestressed-torsion successor v1.0.1](../../../../successors/prestressed-torsion-v1.0.1/README.md)
adds tension-torsion and cubic rigidity to the prior isolated centrifugal
section model. It eliminates axial strain quasistatically under a prescribed
reference centrifugal tension, then closes static pitch and the first
torsional frequency. The [derivation](../../../../successors/prestressed-torsion-v1.0.1/reference.md)
states the small-strain energy, reference-load approximation and continuous
error bounds. Axial inertia and load feedback through extension remain absent.
This is not a complete rotating-blade model or physical validation.

All 36 exposed conditions have enclosed mathematical equilibria and positive
first torsional frequencies. **Nine fail the inherited authored normal-strain
screen**, all at 12,000 RPM. The other 27 pass that screen. The screen is a
0.005 absolute strain limit for the approximation, not a yield allowable,
safety margin or operating approval. Mathematical solvability is kept separate
from admission to this authored approximation regime.

The geometry, partial NASA E/density, parent J enclosure and three authored
isotropic nu values are unchanged. Four speeds and three root pitches are
reused sensitivity coordinates, not new measurements or qualified operating
points. The parent [isolated-torsion findings](spinning-torsion-v1-findings.md)
retain their original, narrower mechanical boundary.

At central nu=1/3, the following intervals are rounded outward. The frequency
change compares the new model with its matched isolated parent. The strain
column is a global upper bound in percent; the threshold is 0.5%.

| Authored RPM | Root pitch (degrees) | Tip elastic twist (degrees) | First frequency (Hz) | Change from isolated parent (%) | Absolute normal-strain upper (%) | Authored screen |
| --- | --- | --- | --- | --- | --- | --- |
| 1200 | 0 | [0.00000, 0.00000] | [487.51521, 487.51677] | [0.10645, 0.10678] | 0.007613 | PASS |
| 1200 | 45 | [-0.05697, -0.05695] | [487.12356, 487.12511] | [0.10663, 0.10696] | 0.007614 | PASS |
| 1200 | 90 | [-0.00001, 0.00001] | [486.73020, 486.73176] | [0.10680, 0.10713] | 0.007613 | PASS |
| 6000 | 0 | [0.00000, 0.00000] | [508.88517, 508.88893] | [2.52962, 2.53039] | 0.190323 | PASS |
| 6000 | 45 | [-1.35663, -1.35657] | [499.80428, 499.80807] | [2.62312, 2.62403] | 0.190490 | PASS |
| 6000 | 90 | [-0.00001, 0.00001] | [489.73912, 489.74293] | [2.73966, 2.74046] | 0.190323 | PASS |
| 12000 | 0 | [0.00000, 0.00000] | [570.25365, 570.29186] | [8.73854, 8.74583] | 0.761290 | FAIL |
| 12000 | 45 | [-4.70117, -4.70080] | [540.77820, 540.81744] | [9.63781, 9.64799] | 0.763962 | FAIL |
| 12000 | 90 | [-0.00001, 0.00001] | [498.71125, 498.75202] | [11.92341, 11.93257] | 0.761290 | FAIL |

The [36-row CSV](prestressed-torsion-results.csv) retains raw interval endpoints,
stationary and matched-parent ratios, strain classifications and numerical
estimates. Constant-angle equilibria have exactly zero elastic twist in the
model; interval subtraction/rounding conservatively surrounds that zero.
The high-speed rows are retained mathematical results outside the authored
strain screen, not admissible hardware predictions.

At 6,000 RPM and 90 degrees, the new frequency is about 489.739–489.743 Hz,
or 0.644–0.646% above the inherited stationary reference near 486.604 Hz.
The isolated section term alone predicted a decrease of about 2.04%.
Adding the tension contribution therefore reverses that reduced-model trend.
This comparison shows sensitivity to omitted mechanics; it does not identify
the actual rotating frequency. At 45 degrees the prestress also reduces the
magnitude of centrifugal untwist relative to the isolated model.

At 12,000 RPM the mean tip-extension/span upper bound is below 0.004845,
while the root-corner normal-strain witness is above 0.007612. Thus the mean
is below the 0.005 threshold while a local strain is above it. This proves the
nine authored rejections without treating mean extension as peak strain.
No material strength limit or population uncertainty is inferred.

The maximum proven uniform profile error is below 3.42e-6 radians and the
maximum relative first-frequency enclosure width below 9.09e-5. The global
cubic contribution to tangent rigidity, normalized by GJ, is below 0.001189;
this is a conservative model bound, not a measured nonlinear correction.
There are 72 primary profile solutions at 64/128 cells. The separate proof
uses monotone constitutive residuals, continuous midpoint/derivative bounds
and three-sine Rayleigh/Temple estimates with the K' term retained. An
initial-flux BVP provides a numerical control. The scalar arithmetic,
admitted section and derivation remain trusted; no formal checker is claimed.

The first [v1](../../../../successors/prestressed-torsion-v1/README.md) scientific
audit passed 764 checks, but its [Python 3.11 primary byte replay](prestressed-torsion-primary-replay.json)
failed. The [diagnostic](prestressed-torsion-v1-portability-diagnostic.json)
locates 108 differences solely in serialized sine-projection coefficients;
the [candidate bytes](prestressed-torsion-v1-replay-3_11-candidate.json) remain
separate from the first outcome. Python's [official documentation](https://docs.python.org/3.12/library/functions.html#sum)
records the changed built-in float summation in 3.12. The
[versioned correction](../../../../successors/prestressed-torsion-v1.0.1/deviation.json)
uses math.fsum explicitly, with no change to physics, grid, audit or tolerances.

The corrected capture has [identical profiles, numerical frequencies and trial coefficients](prestressed-torsion-v1.0.1-outcome-equality.json)
to the original 3.12 capture. All [36 per-case proof records](prestressed-torsion-v1.0.1-proof-equality.json)
also remain identical. Reusing them is not independent scientific confirmation.
The original failed cross-runtime replay stays failed; its
[same-runtime replay](prestressed-torsion-v1-same-runtime-replay.json) passes.

Verification and preservation:

- [Development controls](../../../../successors/prestressed-torsion-v1.0.1/development.json):
  24 T1/T2 tests pass in each existing Python 3.12.14 and 3.11.16 runtime.
  A separate authored projection fixture is byte-identical before successor freeze.
- [Corrected independent audit](../../../../successors/prestressed-torsion-v1.0.1/results/independent.json):
  764 checks, 36 enclosed model cases, 27 authored strain passes and nine failures.
- [Exact readback](prestressed-torsion-exact-readback.json): 488 rational checks
  cover section variance, trial norm, residual/Temple algebra, frequency endpoints,
  strain witnesses, mean extension and matched parent ratios.
- [Negative controls](prestressed-torsion-forgeries.json): twelve altered reports
  receive structured rejection on an exposed nonlinear central-nu, 6,000 RPM,
  45-degree case. Identical proof calls are memoized; changed profiles/trials/
  spectral anchors receive fresh calculation. The full 36-case audit is separate.
- [Replay](prestressed-torsion-replay.json): corrected study and audit bytes
  reproduce exactly across 3.12/3.11. Both 17-file versions retain hashes,
  sizes and string nanosecond timestamps; original failure evidence is preserved.
- [Native verification](prestressed-torsion-native-checks.json): 28 tests,
  3,536 sizing ledgers, pilot/main replay, analysis, diagnostics, export
  consistency and 45 earlier FND envelopes pass. The old buffer hypothesis
  remains unsupported.
- [FND envelope](prestressed-torsion-fnd.json): one corrected audit artifact
  and three tamper denials pass using existing 3.12 dependencies. This checks
  structure/integrity, not mechanics, physical validity or operating admission.

The corrected [freeze](../../../../successors/prestressed-torsion-v1.0.1/freeze.json)
binds 12 local files and its [source contract](../../../../successors/prestressed-torsion-v1.0.1/source-contract.json)
pins 182 files, including original v1. The [owner receipt](prestressed-torsion-verification.json)
records live readback and preservation. Existing AE-05 histories, parent
information designs and all earlier first outcomes retain their original scope.

Reference-load feedback, axial inertia, restrained warping/inertia, flap/lag/
gyroscopic coupling, root compliance, aeroelastic forces, damping, material
identification and qualified strength/fatigue remain unresolved. No physical
operating point, full rotor stability or flight/control authority follows,
including for the 27 authored screen passes.

Storage Guard fails at 22.1 GiB free versus 34 GiB required for large work.
Only bounded stdlib computation and existing read-only runtimes are used.
No installation, source export, fresh-installation proof, branch, commit,
push, PR, deployment or physical operation is created.
