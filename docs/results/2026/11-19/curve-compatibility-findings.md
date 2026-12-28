# Common coefficient curves without choosing an interpolant

Last updated: 2026-11-19

The [frozen successor](../../../../successors/curve-compatibility-v1/README.md)
constructs sharp regularity-conditional compatibility bounds for all six
previously exposed UIUC advancing sweeps. It retains 106 signed rows and 212
CT/CP observations. All 36 individual/pooled function families have complete
piecewise-affine allowance-versus-slope envelopes covering every L>=0:
**334 certified segments**, 216 diagnostic slope queries and 144 error-budget
queries. Thirty-five budget queries are impossible for every finite L.

The results concern fixed printed J coordinates and conditional coefficient
printing boxes. They neither test physical RPM invariance nor isolate a
Reynolds effect. No physically justified slope cap, coordinate error model or
instrument tolerance has been supplied.

## What the sharp bound means

For each coefficient value, retain its closed half-last-decimal interval
[l_i,u_i]. An additional absolute allowance epsilon expands it symmetrically.
The [derivation](../../../../successors/curve-compatibility-v1/reference.md)
proves that a common L-Lipschitz function exists exactly when every ordered
pair satisfies l_i-u_j-L*d(i,j)<=2epsilon. For the optional nonincreasing
family the directed distance is max(J_j-J_i,0); otherwise it is |J_j-J_i|.
The maximum of these affine lower bounds and zero is the exact optimum.
An explicit cone extension supplies a matching feasible function. No straight
segments between measured points, smoothing or extrapolated accuracy are
assumed.

Each nominal propeller pair is processed independently by CT/CP, both shape
families and LOW/HIGH/POOLED cohorts: 3x2x2x3=36. Source labels identify the
low/high nominal RPM files; they do not authenticate a common specimen or
matched environment. Negative-thrust rows remain. Published eta lexemes are
preserved, but are not extra constraints in this channelwise study.

## Pooled results and representation obstructions

The following values are exact terminating decimals in dimensionless
coefficient units. L=0.2 and epsilon=0.001 are authored diagnostic coordinates,
not physically calibrated thresholds. A positive infinite-slope floor means
that no choice of finite slope removes the stated representation discrepancy.

| Nominal label | Channel | Shape | Infinite-slope epsilon floor | epsilon at L=0.2 | Minimum L at epsilon=0.001 |
|---|---|---|---:|---:|---:|
| apce_10x5 | CT | LIPSCHITZ | 0.002500 | 0.004900 | No finite L |
| apce_10x5 | CT | NONINCREASING_LIPSCHITZ | 0.005200 | 0.005200 | No finite L |
| apce_10x5 | CP | LIPSCHITZ | 0.001150 | 0.001750 | No finite L |
| apce_10x5 | CP | NONINCREASING_LIPSCHITZ | 0.002500 | 0.002500 | No finite L |
| apce_10x7 | CT | LIPSCHITZ | 0.001850 | 0.006450 | No finite L |
| apce_10x7 | CT | NONINCREASING_LIPSCHITZ | 0.004750 | 0.006450 | No finite L |
| apce_10x7 | CP | LIPSCHITZ | 0.000650 | 0.001350 | 0.2875 |
| apce_10x7 | CP | NONINCREASING_LIPSCHITZ | 0.002150 | 0.002150 | No finite L |
| apcsf_10x7 | CT | LIPSCHITZ | 0.000000 | 0.015050 | 12.7 |
| apcsf_10x7 | CT | NONINCREASING_LIPSCHITZ | 0.006350 | 0.015050 | No finite L |
| apcsf_10x7 | CP | LIPSCHITZ | 0.000000 | 0.005000 | 7.6 |
| apcsf_10x7 | CP | NONINCREASING_LIPSCHITZ | 0.004850 | 0.005000 | No finite L |

Four of six pooled LIPSCHITZ families have positive floors from conflicting
values at exactly equal printed J centers. Their source-pair certificates
are retained in every full envelope. The Slow Flyer coordinates have no such
zero-distance obstruction, but small vertical budgets require steep curves.
J is rounded in the source; allowing coordinate intervals would change this
mathematical problem and needs its own successor. These fixed-coordinate
obstructions are not physical error bounds or a metrology diagnosis.

Single-run controls prevent pooling conflicts from being read as pure RPM
effects. The APC10x7 CP LOW and HIGH runs already have nonincreasing floors
of 0.000200 and 0.000650, respectively, from internal rises. The other ten
single-run nonincreasing families have zero infinite-slope floors. The pooled
allowance exceeds the maximum single-run allowance in **60 of 72** comparisons
at the six declared slope caps; all 12 equal-cost comparisons remain. This
count is conditional on the selected caps and does not locate a continuous
maximum of the pooling penalty.

## Evidence and independent checks

The [source binding](../../../../successors/curve-compatibility-v1/source-binding.json)
reopens the parent's frozen code, acquisition record, results and six raw
bodies in place. No source is downloaded again, copied, re-corrected or fitted
to a new physical model. All data were already exposed. The
[local freeze](../../../../successors/curve-compatibility-v1/freeze.json)
precedes the complete matrix; it is not external preregistration.

The separate auditor imports no primary parser, model or hull algorithm.
It independently parses all source lexemes and checks 215,809 segment/pair
certificates over complete finite and infinite slope intervals. It checks
197,038 primal interval/pair inequalities and constructs 325 additional
feasible assignments by forward/backward interval propagation. The written
extension theorem and exact-rational arithmetic are shared assumptions;
neither checker is a formal proof system or independent physical experiment.

Twenty T2 controls pass per Python runtime. Four exact study/audit replays
pass across Python3.11/3.12. Twelve complete-report corruptions are refused.
Five derived FND artifacts and 15 structured hash/producer/unit tamper refusals
pass; the six existing source dataset records are reused, not reissued as new
observations. All eight native AE03 checks pass, including 28 unit tests per
runtime, pilot/main replay, analysis, 3,536 independently accounted sizing
ledgers and native FND checks. Original negative/inconclusive native outcomes
remain unchanged.

The [analysis](curve-compatibility-analysis.json) binds complete
[334-segment](curve-compatibility-segments.csv), [216-slope-query](curve-compatibility-slopes.csv),
[144-budget-query](curve-compatibility-budgets.csv) and [72-pooling-comparison](curve-compatibility-pooling.csv)
tables, retaining exact rational values and all impossible cases. The
[owner receipt](curve-compatibility-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/curve-compatibility-verification.json)
record full table readback and preservation of earlier science/repositories.

## Applicability and next evidence

The [UIUC Version3 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected for RPM labels and the corrected online-data lineage.
[Brandt and Selig2011, page1](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf)
was inspected for fixed-RPM tunnel-speed sweep context. Neither supplies a
numerical slope/error budget for this study or proves common specimen identity.
No Reynolds/material attribution, physical coefficient uncertainty, independent
holdout, native component-map admission, aircraft validity or hardware authority
follows. Rights/metrology review remains open. A useful next question is whether
the compatibility conclusions survive explicit J-coordinate intervals and
independently justified regularity/error bounds. Fresh installation/source
export remain storage-gated; no environments, Git publication or recovered-laptop
merge were performed. The full portfolio goal remains active.
