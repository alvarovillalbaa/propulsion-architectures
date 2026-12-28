# A torsional observable improves material information conditionally

The [torsion-observation successor](../../../../successors/torsion-observation-v1/README.md)
adds a separate **nonrotating** torsional frequency to the exposed 2P/3P
crossing-information analysis. With a known torsion geometry/model factor,
the three observations distinguish three local groups: E/rho, G/rho and the
shear-correction factor. Common scaling of E, G and density remains invisible.
If the torsion factor is free, another exact ambiguity returns. No property
is identified from measurements.

## Forward observable and section verification

The new forward model is a uniform prismatic Saint-Venant beam with root twist
fixed and tip torque zero. Its fundamental frequency is
`f_t=1/(4L)*sqrt(G*J/(rho*Ip))`. This is a separate hypothetical stationary
measurement, not a torsional mode of the spinning blade. Restrained warping,
warping inertia, clamp compliance and three-dimensional dynamic corrections
remain unvalidated. The [derivation and source scope](../../../../successors/torsion-observation-v1/reference.md)
identify the equations read and the experimental data that were not imported.

For the inherited 0.45 m span and 0.04 by 0.006 m rectangle, the section gives
`Ip=3.272e−8 m^4` and `J≈2.60773248588e−9 m^4`. Three increasing tanh-series
truncations retain J enclosures. An independent positive double Fourier
solution of the Prandtl section equation gives intersecting, nested enclosures.
At 128 terms/order, relative enclosure widths are 3.08e−12 and 8.06e−7,
respectively. Directed arithmetic, positive-tail comparisons and a rational
Machin pi certificate support these bounds within the section model; they
are not physical material or dynamic-model uncertainty.

Using the source E/density card and authored isotropic ratios gives:

| Authored nu | Fundamental nonrotating torsion frequency |
| --- | ---: |
| 0.25 | 502.562448 Hz |
| 1/3 | 486.603998 Hz |
| 0.4 | 474.876877 Hz |

The [nine-row frequency table](torsion-observation-frequencies.csv) retains
all truncations and exact rational frequency endpoints. No observed frequencies
or measured shear properties enter this calculation.

## What improves, and what remains weak

At the central assumptions and a common authored 1e−6 bound on each logged
frequency, the prior two-crossing conditional linear nu radius was about
0.139656. With the torsional observable and known `Q=J/(Ip*L²)`, it becomes
**0.000038574**, about 3,621 times smaller in this local calculation.
The earlier nu conversion assumed a known shear correction; the new design
instead assumes known Q and allows the shear correction to be inferred locally.
These are different conditional information designs, not measured accuracies.

The benefit is sensitive to torsion-factor error:

| Authored bound on log Q | Central linear nu radius | Radius in log shear correction |
| --- | ---: | ---: |
| 0 | 0.000038574 | 0.104717 |
| 0.001 | 0.001371907 | 0.105717 |
| 0.01 | 0.013371907 | 0.114717 |

A hypothetical 1% log-factor error already prevents the authored 0.01 nu target
in this scenario. The shear correction remains weakly informed even with Q
known. The three-group Jacobian condition number is about 52,344 in its stated
coordinates; it should not be compared directly with the prior two-group
condition number as if their parameter coordinates were identical.

If Q is unconstrained, the full Jacobian in `(lnE,lnG,lnrho,lnkappa_s,lnQ)`
has the additional exact null direction `(0,1,0,-1,-1)`. Changing G can be
hidden by reciprocal changes in the section correction and torsion factor.
The [54-row error table](torsion-observation-error-boxes.csv) preserves every
authored frequency/Q budget across both parent spaces and all three nu values.
These boxes are exact local propagations of saved numerical sensitivities;
they do not bound a nonlinear inverse or define physical confidence intervals.

The Q scenarios perturb the torsion-specific geometry/model factor while
holding parent flap geometry fixed. They do not propagate correlated geometry
errors through all three observables. Actual section, length, clamp and
model-discrepancy evidence is still required before treating any budget as
physically supported.

## Verification and retained scope

The [first independent audit](../../../../successors/torsion-observation-v1/results/independent.json)
passes **2,862 checks**. It compares the distinct section formulations, exact
Gauss-Jordan inverses and a cubic Gram-spectrum solver against the primary
closed inverse and Jacobi condition calculation. The latter agree to a scaled
gap below 1.1e−51. Eight parent shifted spectra are reused as exposed derivative
controls; no new rotating eigen experiments are claimed.

[Exact raw readback](torsion-observation-exact-boxes.json) passes 6,343 rational
predicates over six Jacobians, 54 boxes and 720 vertices. [Six forged studies](torsion-observation-forgeries.json)
are denied, including erased geometry dependence and false calibration claims.
[Four byte-exact replays](torsion-observation-replay.json) on Python 3.12/3.11
preserve all 15 frozen source/first-output files. Ten development tests pass on
each runtime. [Native checks](torsion-observation-native-checks.json) retain
28 unit tests, 3,536 ledgers, analysis, diagnostics, export and 45 legacy FND
envelopes. [One new envelope](torsion-observation-fnd.json) passes integrity and
three tamper checks; FND does not validate the mechanics or measurements.
The [owner receipt](torsion-observation-verification.json) binds the evidence.

Independent density or modulus information is still needed for absolute
material scale. Measured torsional/section behavior, shared-geometry calibration,
mode assignment and coupled rotor physics remain open, along with qualified
strength, fatigue and operation. Earlier studies and failed audits remain
unchanged. Source export and fresh installation remain storage-gated.
