# Shared CT/CP coordinates: a certified null penalty

Last updated: 2026-11-19

The [frozen successor](../../../../successors/shared-coordinates-v1/README.md)
now requires CT and CP to use the same J position in every published row.
For all **108 source queries**, the exact joint optimum equals the maximum
of the parent's separately optimized channel optima: **zero extra sharing
penalty**. All 132 possible coordinate-order optima and explicit simultaneous
primals are retained. This closes a model-existence gap; it does not calibrate
physical coordinates or establish a real propeller map.

The six exposed UIUC files, 106 signed rows and 212 coefficient observations
are reused in place. There are 18 joint families: three nominal labels, two
common shape classes and three cohorts, each at six inherited caps. Both
channels use the same authored absolute allowance and slope cap. Printing
boxes and this normalization remain conditional assumptions, not instrument
uncertainty, channel covariance or physically justified tolerances.

## Full paired budget denominators

| Joint decision | Count |
|---|---:|
| IMPOSSIBLE_FOR_ALL_COORDINATES | 317 |
| COORDINATE_DEPENDENT | 0 |
| COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR | 115 |
| Total | 432 |

“Compatible for every coordinate vector” means forall J exists a potentially
different function pair at that budget, not one fixed pair for all J.
No budget becomes newly impossible solely because of coordinate sharing in
this source matrix. All 432 decisions match the paired independent-channel
criterion. They are nested mathematical views, not independent experiments.

The parent's 864 decisions concern individual channels. Its five intermediate
CP views do not become physically resolved by this study: the paired criterion
requires CT and CP at the same budget, and CT already excludes those borderline
settings. The absence of intermediate joint views must not be described as a
beneficial effect of sharing coordinates or a reduction in measurement error.
All earlier individual-channel outcomes remain immutable.

At L=0.2 and budget0.005, the pooled results are below. All displayed numbers
are exact terminating dimensionless decimals. “Every J” denotes the forall J
exists function-pair criterion; “No J” denotes existential incompatibility.

| Nominal label | Shape | Independent best | Shared best | Fixed centers | Joint worst | Sharing penalty | At budget 0.005 |
|---|---|---:|---:|---:|---:|---:|---|
| apce_10x5 | LIPSCHITZ | 0.004800 | 0.004800 | 0.004900 | 0.005000 | 0 | Every J |
| apce_10x5 | NONINCREASING_LIPSCHITZ | 0.005200 | 0.005200 | 0.005200 | 0.005200 | 0 | No J |
| apce_10x7 | LIPSCHITZ | 0.006350 | 0.006350 | 0.006450 | 0.006550 | 0 | No J |
| apce_10x7 | NONINCREASING_LIPSCHITZ | 0.006350 | 0.006350 | 0.006450 | 0.006550 | 0 | No J |
| apcsf_10x7 | LIPSCHITZ | 0.014950 | 0.014950 | 0.015050 | 0.015150 | 0 | No J |
| apcsf_10x7 | NONINCREASING_LIPSCHITZ | 0.014950 | 0.014950 | 0.015050 | 0.015150 | 0 | No J |

## Why the null result needed joint witnesses

The [derivation](../../../../successors/shared-coordinates-v1/reference.md)
eliminates coefficient values using the interval-extension theorem. At a fixed
coordinate order, each channel supplies minimum separations between row
positions. A path can combine CT and CP gaps. Exact dynamic programming
enumerates the strongest path intercept for every ending row and gap count,
while monotone-rise floors and constant-function bounds remain explicit.
A tight path/floor lower certificate and one shared-coordinate primal prove
each order optimum. All coordinate orders are independently enumerated and
retained, including losing alternatives.

The model therefore establishes actual simultaneous realizability at the
independent-channel lower bound for every source query. Equality is not
assumed from two separate fits. Likewise the joint worst allowance is proved
to equal the maximum of the two scalar worst allowances; an attained shared
coordinate vector and both coefficient functions certify that bound. All
coordinate/value records are witnesses inside the written model, not corrected
or estimated apparatus measurements.

The [authored three-row counterexample](../../../../successors/shared-coordinates-v1/counterexample.json)
shows why the result cannot be generalized. CT alone needs the middle row at
J=1.5 for zero error, while CP alone needs it at J=0.5. One common position
requires epsilon>=1/4; J=1 and simultaneous coefficient values attain it.
The same fixture is checked in both shape classes:

| Authored shape | Independent minimum | Shared minimum | Extra penalty |
|---|---:|---:|---:|
| LIPSCHITZ | 0 | 1/4 | 1/4 |
| NONINCREASING_LIPSCHITZ | 0 | 1/4 | 1/4 |

These are two mathematical views of one T2 fixture, not two empirical samples.
Its active lower chain switches between CT and CP. The source null outcome
does not imply that channelwise optimal coordinates are always compatible.

## Verification and retained development failure

The [source binding](../../../../successors/shared-coordinates-v1/source-binding.json)
pins the full ancestor source chain and raw bodies in place. Parent scalar
optimum proof results are explicitly reused and read back, not reclassified as
fresh phase runs. No raw coefficient file is downloaded again, copied or
modified, and no native map or solver is changed. All source data were already
exposed. The [local freeze](../../../../successors/shared-coordinates-v1/freeze.json)
precedes the complete matrix; it is not external preregistration.

The first development run had two errors from a strict zip over unequal path
list lengths. That [pre-freeze failure](shared-coordinates-pre-freeze-control-failure.json)
and its narrow correction are preserved. It occurred before any full scientific
matrix or freeze. All 24 controls subsequently pass per runtime. The first
frozen study and audit pass, followed by four exact phase replays across
Python3.11/3.12, with no frozen source or first-outcome changes.

The independent auditor uses a separate Decimal source parser, topological
order enumeration and original-coordinate checks. It imports no primary DP,
primal builder or study. It checks 343,770 source/fixture interval and pair
inequalities and 117 lower-certificate links, including the authored examples.
The written interval-extension theorem, source records, parent scalar proof
results and exact-rational arithmetic remain shared assumptions. This is
certificate checking, not a formal proof system or independent experiment.

Twelve complete-report corruptions are refused. Five derived FND artifact
envelopes and 15 structured hash/producer/unit tamper refusals pass. The six
existing source datasets are reused, not reissued as new observations. All
eight native AE03 checks pass, including 28 unit tests per runtime, pilot/main
replay and analysis, 3,536 sizing ledgers and native FND validation. Original
negative and inconclusive native results remain unchanged.

The [analysis](shared-coordinates-analysis.json) binds complete
[108-query](shared-coordinates-queries.csv), [432-budget](shared-coordinates-budgets.csv),
[132-order](shared-coordinates-orders.csv) and [5,880-shared-assignment](shared-coordinates-assignments.csv)
tables. Each assignment row contains one J, CT and CP together. The
[owner receipt](shared-coordinates-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/shared-coordinates-verification.json)
record complete table/vector readback and preservation of earlier science.

## Applicability and next evidence

[Miné2006, section3.1](https://perso.lip6.fr/Antoine.Mine/publi/article-mine-HOSC06.pdf)
was inspected for weighted difference-constraint context; the new path
derivation is written in the reference. The
[UIUC Version3 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected for coefficient/RPM/correction context. Neither supplies the
missing apparatus metrology, channel covariance, physical slope cap or common
specimen authentication. Shared model coordinates establish no physical
calibration, RPM/Reynolds/material effect, native component admission, aircraft
validity, hardware authority or safety certification. Eta is not an additional
constraint, and only six caps are optimized. Rights/metrology review remains
open. The next useful evidence is independently justified coordinate/coefficient
uncertainty and regularity before physical map admission. Source export/fresh
installation remain storage-gated. No environment, Git publication or recovered
laptop merge was performed. The full portfolio goal remains active.
