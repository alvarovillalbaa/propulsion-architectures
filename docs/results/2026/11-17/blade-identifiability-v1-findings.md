# Crossing precision does not identify four material and section properties

The [identifiability successor](../../../../successors/blade-identifiability-v1/README.md)
shows two exact ambiguities in the existing rotating two-field beam model.
Scaling E, G and density together leaves every crossing frequency unchanged.
Reciprocal changes of G and the shear-correction factor also leave the operator
unchanged. Therefore even perfect frequency observations cannot separately
identify all four quantities from this model at fixed geometry.

The remaining two parameter groups are locally distinguishable from the 2P/3P
roots, but their inverse is poorly conditioned. At the authored central
Poisson ratio 1/3, the numerical condition number is approximately **52,371**.
This is an information limit of the stated observables/model, not an estimate
of actual material variability or a calibrated measurement uncertainty.

## What the two roots can distinguish

The dimensionless operator depends on sigma, proportional to kappa_s G/E,
and the physical frequency scale is proportional to sqrt(E/rho). Define
`a=ln(E/rho)` and `b=ln(kappa_s G/E)`. The local log-frequency Jacobian has
rows `(1/2,s2)` and `(1/2,s3)`, where each s is half the shear fraction of the
crossing mode's elastic energy. The [derivation](../../../../successors/blade-identifiability-v1/reference.md)
and [frozen protocol](../../../../successors/blade-identifiability-v1/protocol.json)
state the assumptions and two structural null vectors explicitly.

Fine FE128 results are:

| Authored nu | s2 | s3 | Group-Jacobian condition number |
| --- | ---: | ---: | ---: |
| 0.25 | 0.000129474 | 0.000111571 | 55,859 |
| 1/3 | 0.000138102 | 0.000119008 | 52,371 |
| 0.4 | 0.000145005 | 0.000124956 | 49,880 |

The [36-row sensitivity table](blade-identifiability-sensitivities.csv) retains
all 18 FE reconstructions and 18 independent global-polynomial spectra.
Small differences between s2 and s3 cause the amplification; the root locations
being numerically precise does not remove that near-collinearity.

## Authored reading-error experiment

For independently bounded log-RPM errors `|e2|,|e3|<=epsilon`, the linearized
group error obeys `db=(e3-e2)/(s3-s2)`. Exact rational inversion of each saved
numerical Jacobian gives all four box vertices and their attained worst-case
radii. At the central ratio, FE128 gives:

| Authored log-RPM budget | Radius in ln(E/rho) | Radius in ln(kappa_s G/E) | Conditional linear nu radius |
| --- | ---: | ---: | ---: |
| 1e−6 | 0.00002693 | 0.104742 | 0.139656 |
| 1e−5 | 0.00026930 | 1.047419 | 1.396559 |
| 1e−4 | 0.00269302 | 10.474194 | 13.965591 |

The nu column additionally assumes isotropy and an independently known fixed
shear correction. The inherited 5/6 factor is authored, not such a measurement.
These are local linearization diagnostics. Large radii do not bound a nonlinear
inverse or imply physically admissible Poisson ratios outside their domain.
There is no statistical confidence claim or instrument-error estimate.

To keep the conditional linear nu error at most 0.01 under this box model,
the equal log-RPM budget would need to be about **7.16e−8**, or 0.0716 parts
per million. At the central roots that corresponds to about 0.000064 RPM for
2P and 0.000038 RPM for 3P. Meeting this hypothetical reading budget would
still leave geometry, mode assignment, clamp compliance and model error open.
It is not a complete measurement specification or material qualification.
The [54-row inverse table](blade-identifiability-inverse.csv) keeps every
discretization and authored error budget.

## Verification and preserved development failures

The [independent audit](../../../../successors/blade-identifiability-v1/results/independent.json)
passes **1,477 checks**. Primary modes use banded inverse iteration on the frozen
FE crossing pencil; derivatives use their elastic/shear forms. Independent
global polynomial fields use rational integration and a full dense spectrum.
Eight extra spectra at shifted log-sigma values check frequency derivatives
through centered differences and Richardson extrapolation.

The largest FE128/polynomial24 sensitivity difference is 2.64e−14; the
polynomial18/24 difference is below 3.2e−33. Richardson derivatives agree
within 2.87e−19. Fine pair condition numbers agree to a scaled difference below
8.7e−10. These are numerical comparisons, not continuum or physical accuracy
certificates. Twelve exact parameter-similarity controls and an exact
nu/shear-factor exchange check the structural ambiguities without claiming
new transformed-material eigen experiments.

[Raw exact readback](blade-identifiability-exact-boxes.json) verifies 1,568
rational predicates across 18 saved Jacobians, 54 boxes and 216 vertices.
[Six scientific forgeries](blade-identifiability-forgeries.json) are denied.
[Four byte-exact replays](blade-identifiability-replay.json) on existing
Python 3.12/3.11 preserve all 15 stage source/first-output files. Nine development
tests pass on each runtime. The [development record](blade-identifiability-development-events.json)
retains an incomplete pseudo-card failure and an inverse-iteration RHS error;
both were corrected before sealing, without loosening gates or changing an
earlier scientific source.

[Native checks](blade-identifiability-native-checks.json) pass 28 legacy tests,
3,536 pilot/main ledgers, analysis, diagnostics, export and 45 legacy FND
envelopes. [One new FND envelope](blade-identifiability-fnd.json) passes integrity
and three tamper checks; it does not establish identifiability from physical
observations. The [owner receipt](blade-identifiability-verification.json)
binds local source and evidence.

## Consequences for future materials work

Two crossing frequencies alone are a weak basis for separating bending and
shear properties in this slender beam. Independent density/geometry evidence
and an independently justified section correction are needed to resolve the
structural ambiguities. More shear-sensitive modes, torsional observables or
mode shapes are candidates for a separate information/validation study.
No E, G, rho, nu, damping or load is identified here. Physical calibration,
qualified strength/fatigue, coupled rotor physics and operating authority remain
open. Earlier forward results and failed audits stay immutable. Source export
and fresh installation remain deferred under the failed storage reserve.
