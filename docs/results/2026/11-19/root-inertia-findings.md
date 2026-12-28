# Root inertia breaks the two-readout material/support inference

The stationary torsion model now includes concentrated root rotational inertia.
Across all 35 authored cases, 70 distinct correlated parameter alternatives
preserve both static tip compliance and first frequency. These two readouts
therefore do not uniquely identify material rigidity, root stiffness and unknown
root inertia in this model. The earlier massless-root result retains its stated
known-inertia assumptions and original outcomes.

Read the [registered protocol](../../../../successors/root-inertia-v1/protocol.json),
[energy derivation and local ambiguity construction](../../../../successors/root-inertia-v1/reference.md),
[frozen input card](../../../../successors/root-inertia-v1/inputs.json),
[first spectrum](../../../../successors/root-inertia-v1/results/study.json) and
[independent audit](../../../../successors/root-inertia-v1/results/audit.json).
The [analysis](root-inertia-analysis.json) and [verification](root-inertia-verification.json)
bind the exact payloads and readable tables. This is a local freeze before the
new matrix, not external preregistration or a new empirical holdout.

## What the additional inertia changes

With D=GJ, rod polar mass per length m, span L, root spring K and root inertia Jr,
define kappa=K L/D and mu=Jr/(m L). The energy-derived boundary equation is
beta tan(beta)+mu beta²=kappa, with omega²=D beta²/(m L²).
Static tip compliance remains L/D+1/K: inertia changes dynamics, not the static
series-compliance identity.

The first root is in (0,pi/2). Each later root occupies a full interval between
tangent poles. Nineteen higher roots in this matrix lie below their massless
n*pi lower bound; reusing only the old half-branch would miss them. Positive
conservative energy establishes a stationary positive spectrum, not stability
of a spinning rotor.

All 105 continuum modes pass signed interval brackets. All 315 finite-element
eigenvalue brackets pass exact inertia counts; the independent rational
block-LDL implementation checks 630 endpoints. Each of the 105 finest-mesh
frequency gaps is below the registered 0.1% gate; the largest certified upper
gap is less than 0.062761%. Coarser 16/32-element results remain alongside the
64-element results in the [complete FE table](root-inertia-FE.csv).

## Counterfactual inference using the massless-root model

The static/frequency signature S=omega1² Ctip m L has massless admissible range
(1,pi²/4). Five new cases fall outside it and remain `INCOMPATIBLE`, with no
fabricated G estimate. Thirty admit a counterfactual massless fit. Its material
ratio can be very large even though adding root inertia lowers first frequency:
that fit simultaneously changes the inferred support as well as G.

The table groups the seven kappa values at each mu. Numeric extrema are rounded
outward to six decimals across this finite authored matrix. They are not
physical uncertainty ranges; the mu=0 G bounds enclose the exact control 1.

| mu | Admitted massless pair | Incompatible | f1 / massless f1 range | Admitted inferred G / true G range |
| --- | --- | --- | --- | --- |
| 0 | 7 | 0 | [1.000000, 1.000000] | [0.999999, 1.000001] |
| 1/16 | 7 | 0 | [0.971925, 1.000000] | [1.000000, 11.339459] |
| 1/4 | 6 | 1 | [0.899661, 1.000000] | [1.000000, 1.433187] |
| 1 | 5 | 2 | [0.715859, 1.000000] | [1.000000, 1.046209] |
| 4 | 5 | 2 | [0.454348, 1.000000] | [1.000000, 1.389917] |

The largest admitted G ratio occurs at kappa=1/10, mu=1/16: it lies within
[11.339458, 11.339459]. Its signature lies within [1.005371, 1.005372], near
the massless range boundary. This exposed example illustrates inverse
conditioning and omitted inertia, not evidence of a stiffer physical material.
The [35-case](root-inertia-cases.csv), [105-mode](root-inertia-modes.csv) and
[five-row summary](root-inertia-summary.csv) tables retain all outcomes.

## Worked equal-readout alternative

For the postcapture example kappa=1, mu=1/4, beta1 lies in [0.805256, 0.805257]
and first frequency is [0.935981, 0.935982] times the massless value at the
same support. Fitting the massless static/frequency pair instead gives
Ghat/G in [1.433186, 1.433187].

Choose alternative kappa=101/100 and rigidity ratio D_a/D=201/202. The physical
spring ratio is K_a/K=201/200. The defining first-branch beta_a and inertia
mu_a give mu_a in [0.255740, 0.255741], with exactly equal compliance and
frequency by the correlated equations. With E held independently fixed and
the authored source nu=1/3, the alternative nu is 205/603. All 210 such
fixed-E diagnostics remain inside the isotropic algebraic domain (-1,1/2).
That domain check does not qualify a material.

Both small registered support changes are retained for each forward case in
the [70-witness table](root-inertia-alternatives.csv). Their coefficient
enclosures describe correlated definitions, not Cartesian boxes whose every
point matches the readouts. They demonstrate local nonuniqueness, not the
maximum possible physical ambiguity. Independent root-inertia or rigidity
measurements could remove some of this ambiguity; informative higher-mode
data deserve a separately registered inverse study.

## Verification and limits

The primary uses the unchanged owner Decimal60 directed arithmetic. A separate
Decimal110 reconstruction imports no primary spectrum, FE or interval modules.
It checks roots, modal mass, inverse and alternative quantities against the
same written model, and independently assembles rational FE matrices. Seven
massless first roots match the parent; seven exact static controls and all
105 modal mass controls pass. Shared written equations and arguments remain
part of the evidence; this is not a formal proof assistant.

The [development controls](root-inertia-development-controls.json) contain
23 passing tests in each existing runtime. Four byte-exact phase replays,
12 complete-report negative controls, six FND envelopes with 18 tamper
refusals, and current native replay/verification are recorded in the
[verification receipt](root-inertia-verification.json). FND admission verifies
record structure and raw integrity, not physics. The original 28 native unit
tests and all 272 pilot / 3264 main scheduled evaluations are checked per runtime.

The [first development failure](root-inertia-development-first-failure.json)
preserves a test-side default Decimal rounding mistake corrected before freeze.
The [freeze-helper failure](root-inertia-freeze-helper-first-failure.json)
preserves a metadata-shape comparison mistake before any scientific capture.
Neither changed a physical equation, input, mesh or numerical acceptance gate.
No first scientific result was replaced.

All earlier energy, thermal, section, spinning, root-compliance and failed
studies remain intact. This new system has no damping, warping, attachment
stress, centrifugal, flap/lag, gyroscopic or aeroelastic coupling. There are
no new physical observations, calibrated material/support parameters, qualified
strength/fatigue limits, aircraft validity or operating authority.

Storage Guard reports 13.8 GiB free against 34 GiB required at start. Work uses
existing runtimes and bounded in-place evidence; no environment, large build,
source-tree copy, hardware run, source export or fresh installation was made.
Recovered laptop data remains uninspected and unmerged. The next useful step
is to determine which independently characterized inertia/support or multimode
observables distinguish these alternatives before physical material inference.
