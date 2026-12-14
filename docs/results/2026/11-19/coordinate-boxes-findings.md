# Coefficient compatibility with explicit J printing boxes

Last updated: 2026-11-19

The [frozen successor](../../../../successors/coordinate-boxes-v1/README.md)
computes exact best and worst required coefficient allowances when J moves
independently inside closed half-last-digit printing boxes. All six exposed
UIUC files, 106 signed rows and 212 CT/CP observations are retained in place.
Across 36 inherited function families and six slope caps, all 216 queries
and 264 coordinate-order optima are certified. Their 864 budget decisions are:

| Decision | Count | Mathematical meaning |
|---|---:|---|
| IMPOSSIBLE_FOR_ALL_COORDINATES | 544 | No permitted J vector admits a compatible function at this budget |
| COORDINATE_DEPENDENT | 5 | Some permitted J vectors admit a function and others do not |
| COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR | 315 | For every permitted J vector, some compatible function exists |

The last row allows the function to depend on J. It does not identify one
fixed function that works for all errors. CT and CP can use different
coordinate assignments; this is not a joint coordinate calibration. Printing
boxes, slope caps and extra budgets are conditional assumptions, not instrument
metrology, physical uncertainty, error probabilities or acceptance tolerances.
The 864 views are nested diagnostics, not independent physical samples.

## Sharp optima with realizable positions

The [derivation](../../../../successors/coordinate-boxes-v1/reference.md)
transforms every permitted order into rational octagonal constraints. Exact
negative-cycle roots give lower bounds on epsilon; original-coordinate
assignments achieve them. Every order is retained, including losing choices.
Two repeated-center groups permit two orders each; other source boxes are
disjoint or touch. An independent topological enumeration verifies complete
order coverage. No partial-overlap case is silently approximated.

Of 216 queries, 97 have a strictly lower best allowance than the fixed-center
parent and 93 have a strictly higher worst allowance. The remainder preserve
equality. All satisfy

    pairwise optimistic lower <= joint best <= fixed-center parent <= worst.

The worst bound is exact over the complete coordinate-box product: every
pair inequality is bounded for all J, and an active pair/coordinate witness
attains the bound. Best optima require one simultaneous position assignment.
These positions and coefficient values are mathematical witnesses, not edited
source measurements or estimates of the actual physical test coordinates.

At L=0.2 and extra coefficient budget 0.005, the pooled results are below.
All numbers are exact terminating dimensionless decimals. “Every J” means
forall J exists f; “No J” means existential incompatibility; “Depends on J”
retains both certified outcomes. Neither numeric setting is physically calibrated.

| Nominal label | Channel | Shape | Best epsilon | Fixed-center epsilon | Worst epsilon | At budget 0.005 |
|---|---|---|---:|---:|---:|---|
| apce_10x5 | CT | LIPSCHITZ | 0.004800 | 0.004900 | 0.005000 | Every J |
| apce_10x5 | CT | NONINCREASING_LIPSCHITZ | 0.005200 | 0.005200 | 0.005200 | No J |
| apce_10x5 | CP | LIPSCHITZ | 0.001650 | 0.001750 | 0.001850 | Every J |
| apce_10x5 | CP | NONINCREASING_LIPSCHITZ | 0.002500 | 0.002500 | 0.002500 | Every J |
| apce_10x7 | CT | LIPSCHITZ | 0.006350 | 0.006450 | 0.006550 | No J |
| apce_10x7 | CT | NONINCREASING_LIPSCHITZ | 0.006350 | 0.006450 | 0.006550 | No J |
| apce_10x7 | CP | LIPSCHITZ | 0.001250 | 0.001350 | 0.001450 | Every J |
| apce_10x7 | CP | NONINCREASING_LIPSCHITZ | 0.002150 | 0.002150 | 0.002150 | Every J |
| apcsf_10x7 | CT | LIPSCHITZ | 0.014950 | 0.015050 | 0.015150 | No J |
| apcsf_10x7 | CT | NONINCREASING_LIPSCHITZ | 0.014950 | 0.015050 | 0.015150 | No J |
| apcsf_10x7 | CP | LIPSCHITZ | 0.004900 | 0.005000 | 0.005100 | Depends on J |
| apcsf_10x7 | CP | NONINCREASING_LIPSCHITZ | 0.004900 | 0.005000 | 0.005100 | Depends on J |

## Pairwise-best positions are not a joint solution

The [authored three-point fixture](../../../../successors/coordinate-boxes-v1/counterexample.json)
demonstrates a zero optimistic pair bound but a joint optimum of exactly 1/4.
It is separate T2 mathematics and adds no source row or physical specimen.

The same distinction matters in one published-source query:

| Family | L | Pairwise optimistic lower | Joint best | Difference |
|---|---:|---:|---:|---:|
| apce_10x7:CT:LIPSCHITZ:POOLED | 1/2 | 51/20000 | 53/20000 | 1/10000 |

Thus choosing each pair's farthest permitted separation would understate the
true minimum by 0.0001 in that query. A tight source-constraint cycle and a
matching original-coordinate primal certify the 0.00265 joint optimum.
All other 215 source queries attain their optimistic pair bound; equality is
retained rather than generalized to a theorem for arbitrary data.

## Every coordinate-dependent decision

| Family | L | Extra budget | Fixed-center parent compatible |
|---|---:|---:|---|
| apce_10x5:CP:LIPSCHITZ:POOLED | 1/2 | 1/1000 | False |
| apce_10x5:CP:LIPSCHITZ:POOLED | 1 | 1/1000 | False |
| apce_10x7:CP:LIPSCHITZ:LOW | 1/10 | 1/10000 | False |
| apcsf_10x7:CP:LIPSCHITZ:POOLED | 1/5 | 1/200 | True |
| apcsf_10x7:CP:NONINCREASING_LIPSCHITZ:POOLED | 1/5 | 1/200 | True |

Three formerly incompatible center queries admit some coordinate realization;
two formerly compatible center queries fail for some permitted coordinates.
None is relabelled robustly compatible. All 544 impossible and 315 robustly
compatible cases remain beside them, with exact source/coordinate witnesses.
The earlier 144 minimum-slope budget queries solve a different fixed-coordinate
problem and retain their original outcomes unchanged.

## Verification, provenance and boundaries

The [source binding](../../../../successors/coordinate-boxes-v1/source-binding.json)
reopens the parent and ancestor code, protocols, first reports, acquisition
record and raw bodies. There is no new download, copied raw corpus, source
correction or native solver change. Data were previously exposed; the
[local freeze](../../../../successors/coordinate-boxes-v1/freeze.json) precedes
the full matrix but is not external preregistration or an untouched holdout.

All 24 T2 development controls pass per runtime. The first study and independent
audit pass, followed by four exact phase replays on Python3.11/3.12. The auditor
uses a separate Decimal source parser, topological order enumeration and
original-coordinate primal checks; it imports no primary graph builder,
Bellman-Ford or optimization routine. It checks 349,551 original interval/pair
inequalities and 3,826 allowed closed-cycle edges, including the authored
counterexample. The largest source solve uses five cycle updates, below the
frozen limit of 256. There are no unresolved optimization cases.

The written transform, source records and exact-rational arithmetic remain
shared assumptions. This is certificate checking, not a formal proof system
or independent empirical replication. Twelve complete-report corruptions are
refused. Five derived FND artifacts and 15 structured tamper refusals pass;
the six existing source datasets are reused, not reissued as new observations.
All eight native AE03 checks pass, including 28 unit tests per runtime,
pilot/main replay/analysis, 3,536 sizing ledgers and native FND checks. Original
negative and inconclusive outcomes remain.

The [analysis](coordinate-boxes-analysis.json) binds complete
[216-query](coordinate-boxes-queries.csv), [864-budget](coordinate-boxes-budgets.csv),
[264-order](coordinate-boxes-orders.csv) and [11,760-assignment](coordinate-boxes-assignments.csv)
tables. The [owner receipt](coordinate-boxes-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/coordinate-boxes-verification.json)
record complete cell readback, preserved file metadata and repository states.

[Miné2006, sections2.2 and3.1](https://perso.lip6.fr/Antoine.Mine/publi/article-mine-HOSC06.pdf)
were inspected for rational coherent-graph satisfiability. The
[UIUC Version3 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected for the coefficient/RPM/correction context. Neither establishes
independent instrument errors, physical slope caps, authenticated specimens
or a common CT/CP coordinate assignment. No physical RPM/Reynolds/material
effect, component admission, aircraft validation or operating authority follows.
Only the six declared caps are optimized; a continuous uncertain-coordinate
tradeoff and minimum-slope problem remain separate work. The next useful step
is a joint CT/CP coordinate treatment plus independently justified metrology
and regularity. Source export/fresh installation remain storage-gated. No
environment, Git publication or recovered-laptop merge was performed. The
whole portfolio goal remains active.
