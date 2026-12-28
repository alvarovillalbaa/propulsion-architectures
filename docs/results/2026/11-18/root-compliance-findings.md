# AE-03: root flexibility, torsional frequency and material ambiguity

Date: 2026-11-18. The [root-compliance successor](../../../../successors/root-compliance-v1/README.md)
replaces a perfect clamp in the separate stationary torsional observable with
a positive massless root spring. It retains the existing uniform section,
128-term section/frequency enclosures and three authored Poisson ratios.
Seven finite support ratios plus a symbolic clamp give 24 model cases.
No support or material property is measured, fitted or qualified.

## Conditional mechanics

Let D=GJ, polar mass per length m=ρIp and `kappa=K*L/D`. The uniform stationary
rod has a free tip and root condition `D*theta_x(0)=K*theta(0)`. Its unique first
root satisfies `z*tan(z)=kappa` on (0,pi/2), with frequency relative to a perfect
clamp `r=2z/pi`. A clamped inversion of that reduced frequency returns
`G_apparent/G_true=r²`.

The [derivation](../../../../successors/root-compliance-v1/reference.md) records
the selected mathematical source sections and their limits. The
[NASA TM-X-73112 abstract](https://ntrs.nasa.gov/citations/19760019064)
provides context for a root spring representing pitch-link flexibility; its
full rotor equations were not read or reproduced. This study is nonrotating
and does not modify earlier spinning, prestressed or axial-inertia results.

| K L / GJ | Frequency / clamped | Apparent G / true G | Condition d ln(kappa) / d ln(S) |
|---|---:|---:|---:|
| 0.1 | 0.198022 | 0.039213 | 17.17 |
| 1 | 0.547705 | 0.299981 | 4.35 |
| 10 | 0.909647 | 0.827457 | 11.42 |
| 100 | 0.990100 | 0.980298 | 101.05 |
| 1,000 | 0.999001 | 0.998003 | 1,001.00 |
| 10,000 | 0.999900 | 0.999800 | 10,001.00 |
| 1,000,000 | 0.999999 | 0.999998 | 1,000,001.00 |

Thus a frequency error just below 1% at kappa=100 produces an apparent G bias
of about 1.97%. The continuous conditional threshold for less than or equal to
1% apparent-G bias is kappa at least approximately 198.494642; the corresponding
1% frequency threshold is only 98.991857. These are dimensionless rod-model
thresholds, not approved fixture requirements or measured root properties.

Holding the parent's clamped frequency fixed instead gives the exact ambiguity
family `G_required/G_parent=1/r²`, with a correspondingly changed K. At fixed E,
its nu is `(1+nu_parent)*r²-1`. This differs from the forward clamped-inversion
bias `(1+nu_true)/r²-1`. The nine soft-support forward interpretations outside
the stable isotropic nu domain remain reported; they are not discarded as
unfavorable cases or interpreted as identified unusual materials.

## Relation to existing uncertainty and a prospective extra reading

The parent already includes authored log-Q budgets 0, 0.001 and 0.01.
Root compliance has the equivalent torsional factor `Q_effective/Q=r²`.
None of the finite supports fits the zero budget. Among the declared seven
ratios, 1,000 and larger fit 0.01; 10,000 and larger fit 0.001. Continuous
thresholds are approximately 199.496335 and 1,999.499631 respectively.
This quantifies one support mechanism inside that earlier nuisance factor;
it does not give the old budgets physical coverage or replace their results.

For a hypothetical independent static tip-compliance reading
`C=L/D+1/K` and known polar mass inertia mL, the signature
`S=omega1²*C*m*L=z²+z*cot(z)` increases strictly from 1 to pi²/4. An exact
frequency/compliance pair can therefore distinguish D and K within this rod
model. The log condition of the dimensionless support ratio kappa grows near
both the free and clamped limits, reaching about one million in the stiffest
declared case. This is not a complete uncertainty analysis of dimensional D
and K. Structural uniqueness does not establish practical accuracy. Unknown inertia, geometry,
warping or support dynamics can restore ambiguity. All readouts here are
generated from the same source coefficients, not independent measurements.

## Verification and retained native failures

All seven continuum roots have directed signed brackets of width at most
1e-30. The independent consistent-mass finite-element model solves 28 meshes;
56 exact rational inertia endpoint counts certify their first-eigenvalue
brackets. The largest 256-element upper frequency gap is 1.56894e-6 relative,
below the unchanged 1e-5 gate. Seven exact static finite-element checks and
seven prospective float inverse roundtrips pass. The audit reconstructs all
24 cases; 21 additional dimensional-frequency checks independently scale the
FE eigenvalues using G, J, density, polar section moment and span.

Twenty-four authored T2 controls pass on Python 3.11/3.12. Four exact Python
socket/DNS-denied phase replays pass. Readback checks 255 grouped predicates
and 531 CSV fields. Ten in-memory source/physical-claim forgeries are refused
per runtime. Eight new FND-01 envelopes and three envelope-tamper refusals
check local integrity and structure. The interval kernel and written rod model
remain shared trust boundaries; no physical or full formal validation follows.

The [native check receipt](root-compliance-native-checks.json) retains three
current refusals: pilot replay, main replay and the full native verifier stop
at their original source-inventory guard. The
[diagnosis](root-compliance-native-binding-diagnosis.json) confirms all 23
original frozen bindings are unchanged. The sole extra file,
`scripts/analyze_delivered_coolant.py`, predates this study and is already bound
by the previous workspace receipt. It remains in place. No guard was bypassed,
frozen protocol rewritten or prior bound helper relocated.

Native unit tests, stored-result analysis, diagnostics, envelope regeneration
checks and FND checks pass. They do not replace the refused full replay and
verifier. Historical replay/accounting receipts remain historical. A future
registered source/runtime version must reconcile the additive helper with the
legacy inventory while preserving both original and current evidence.

See [analysis](root-compliance-analysis.json), [support cases](root-compliance-support.csv),
[all dimensional cases](root-compliance-cases.csv), [continuous thresholds](root-compliance-thresholds.csv)
and [canonical verification](root-compliance-verification.json).

## Open physical boundary

Root mass, damping, restrained warping, warping inertia, rotation, centrifugal
loading, thermal gradients and local attachment stresses are excluded. Actual
support compliance, geometry, density and material response need traceable
independent measurements. No material calibration, fatigue strength, aircraft
feasibility, qualified rotor frequency or operating authority is established.
Storage Guard reports 15.2 GiB free against 34.0 GiB required; source export and
fresh installation remain unexecuted. The broader research goal remains active.

