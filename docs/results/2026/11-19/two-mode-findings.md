# AE-03: two stationary modes, uniqueness and error amplification

Adding a correctly labelled second torsional frequency removes the exact-model
ambiguity between rigidity, root stiffness and root inertia when rod geometry
and distributed polar mass are known. A positive Jacobian determinant proves
local rank; a separate monotonicity argument proves at most one compatible
physical triple, rather than inferring global uniqueness from local rank alone.
This is a mathematical result for the declared stationary rod, not measured
material identification or a qualification of a spinning blade.

The [protocol](../../../../successors/two-mode-inference-v1/protocol.json),
[derivation](../../../../successors/two-mode-inference-v1/reference.md),
[study](../../../../successors/two-mode-inference-v1/results/study.json) and
[independent audit](../../../../successors/two-mode-inference-v1/results/audit.json)
consume the first two already exposed parent modes for every one of 35 authored
cases. No new modal solve or observation is counted: 70 parent brackets are
reused, while the parent's third modes, finite elements and 70 equal-two-readout
alternatives remain unchanged. The new question concerns adding information,
not refuting the parent's two-readout nonuniqueness result.

The unknown coordinates are ln(D),ln(K),mu, with D=GJ,K>0 and mu=Jroot/(mL)>=0.
The readout coordinates are ln(Ctip),ln(omega1),ln(omega2). Put k=KL/D and
lambda_i=beta_i². The parent characteristic equation gives
`B_i=k+(1+mu)*lambda_i+(k-mu*lambda_i)²>0`. The factored determinant is

```
det J = (lambda2-lambda1)*[k(k+1)+mu²*lambda1*lambda2]
        / [2(k+1)*B1*B2] > 0.
```

For a fixed compatible static compliance and first frequency, all candidate
triples form a one-parameter family indexed by k. Its physical mu>=0 portion
is connected, and the second frequency decreases strictly along it. This
establishes conditional uniqueness for exact readouts throughout the stated
model, not merely at 35 sampled points. The source-generated triple supplies
existence only for its own readouts. Arbitrary noisy-readout consistency,
nonlinear inverse sets, unknown mode labels, geometry and mass calibration
are not solved. At mu=0, the physical parameter domain is one-sided.

All 35 positive determinant and fixed-pair derivative checks pass. Both matrix
inverse identities enclose the identity at the preregistered numerical width
gate. The exact scale control D,K -> sD,sK keeps k and mu fixed while C -> C/s
and both frequencies -> sqrt(s) times their original values. This is checked
as a correlated algebra control, not an assumed instrument covariance.

Uniqueness does not imply a well-conditioned measurement design. Each case
retains two independent differential-log readout boxes, radii 1e-4 and 1e-6
per coordinate, with all eight vertices. For the linear tangent map, each
parameter radius is the sharp row sum of absolute inverse gains times readout
radii, enclosed by rational interval arithmetic. Across 70 boxes, 35 exceed
the authored 0.01 scaled-parameter-step diagnostic and 35 remain within it.
By card, 1e-4 has 15 within/20 outside; 1e-6 has 20 within/15 outside. No
unresolved numerical classification occurs. This step-size screen does not
establish nonlinear truncation error or physical acceptance.

The complete support sweep below uses the 1e-6 card. Each bound encloses the
largest coordinate radius over all five parent mu values at that support;
different columns can attain their maximum in different cases. Brackets round
outward to six decimals and are numerical enclosures of linear-map quantities,
not physical confidence intervals. The first two radii are differential logs;
the last is an additive dimensionless inertia-ratio step.

| Support k | Cases | Within step diagnostic | Maximum radius ln D | Maximum radius ln K | Maximum additive mu radius |
| --- | ---: | ---: | --- | --- | --- |
| 1/10 | 5 | 5 | [0.000007, 0.000008] | [0.000001, 0.000002] | [0.000016, 0.000017] |
| 1 | 5 | 5 | [0.000005, 0.000006] | [0.000003, 0.000004] | [0.000025, 0.000026] |
| 10 | 5 | 5 | [0.000004, 0.000005] | [0.000034, 0.000035] | [0.000039, 0.000040] |
| 100 | 5 | 5 | [0.000004, 0.000005] | [0.000349, 0.000350] | [0.001281, 0.001282] |
| 1000 | 5 | 0 | [0.000004, 0.000005] | [0.003499, 0.003500] | [0.108817, 0.108818] |
| 10000 | 5 | 0 | [0.000004, 0.000005] | [0.034999, 0.035000] | [10.214335, 10.214336] |
| 1000000 | 5 | 0 | [0.000004, 0.000005] | [3.499999, 3.500000] | [101329.486782, 101329.486783] |

Near the stiffest support, root-inertia amplification is enormous even though
the exact inverse is unique. Those tangent steps can be far outside the
authored parameter range; they must not be treated as finite physical inverse
bounds. Of all 560 vertices, 124 give negative mu and 436 give nonnegative mu.
Every negative step remains visible, including boundary cases at source mu=0;
none is clipped or reinterpreted as a feasible alternative. Nonnegative mu
alone does not qualify the other parameters or a finite nonlinear fit.

The independent implementation imports neither primary model, interval module
nor study. It refines 70 parent brackets with Decimal120 Taylor trigonometry,
differentiates the implicit characteristic equation directly and performs
Gauss-Jordan inversion. Its 3,045 scalar comparisons check determinants,
Jacobians/inverses, family derivatives, scale controls, radii and all vertices
against the primary rational enclosures. Separately, 385 exact rational checks
verify polynomial determinant factorization and two-equation elimination.
Written mechanics, parent brackets and IO are shared. These are implementation
checks, not a proof assistant or independent scientific/laboratory review.

Four complete tables retain [cases](two-mode-cases.csv),
[matrix cells](two-mode-matrices.csv), [boxes](two-mode-boxes.csv) and
[vertices](two-mode-vertices.csv): 1,295 rows and 14,000 cells. The
[analysis record](two-mode-analysis.json) binds every table and displayed bound.
Twenty authored controls pass per runtime; four exact study/audit phase replays
pass on Python 3.11.16/3.12.14. Twelve complete-report forgeries are refused.
Five normalized FND artifacts pass with 15 structured tamper refusals, and five
runtime readbacks pass. No measured dataset or dimensional material estimate
is created.

The first workspace closure stopped on an overly literal prose predicate,
before writing verification receipts. Its [terminal failure](../../../../../docs/results/2026/11-19/two-mode-closure-first-attempt.json)
and first checker are retained. The [closure correction](../../../../../docs/results/2026/11-19/two-mode-closure-correction.json)
checks the actual exclusion sentence with normalized whitespace; scientific
sources, frozen code, study/audit outputs, inputs and numerical gates are unchanged.

Native checks pass in both runtimes: 28 unit tests each, pilot/main exact replay,
analysis, diagnostics, export readback, 3,536 independently accounted sizing
ledgers, delivered-coolant and massless-root readbacks. The current FND verifier
checks 45 envelopes and 34 linked arm bundles. These synthetic accounting
checks provide no additional material or rotor validation.

The [source review](../../../../successors/two-mode-inference-v1/source-review.json)
records inspection of [Bushra, Anwar and Asifa (2025), equation 41](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105)
for the parent spring/inertia boundary form. No published measurement, material
coefficient, original publisher-body digest or figure reproduction is claimed.
The inverse proof is explicitly derived for the pinned parent model.

The [owner receipt](two-mode-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/two-mode-verification.json)
bind new evidence and preservation checks. Earlier spectra, nonuniqueness
witnesses, physical-source discrepancies, failed/corrective versions and native
studies remain unchanged. Source export/fresh installation remain storage-gated;
no environments, dependencies, branches, commits, PRs, infrastructure or hardware
were created. Recovered-laptop work remains unmerged and the portfolio goal is
active. Next useful evidence is independently characterized fixture/rod geometry,
mass, mode identity and sensor calibration, followed by nonlinear noise/model-
discrepancy analysis and separated physical observations. Spin, damping,
warping, coupled rotor dynamics, strength/fatigue and qualification stay open.
