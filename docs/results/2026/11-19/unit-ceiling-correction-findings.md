# The unit efficiency ceiling is an exact, nonattained ideal-model supremum

The [version 1.0.1 successor](../../../../successors/unit-ceiling-v1.0.1/README.md)
resolves all 21 previously unit-upper cases: each admitted function class has
exact peak-efficiency supremum 1, while every individual admitted curve has
its maximum strictly below 1. The result preserves the full denominator of
432 source queries, including 317 incompatible cases and 94 retained strictly
subunit enclosures. The latter exact optima remain unresolved.

This is a statement about the existing ideal axial-disk model and authored
printing/error/regularity classes. The construction approaches unit efficiency
as useful thrust and shaft power both vanish. It supplies no finite-service
efficiency guarantee or physical propeller performance measurement.

## A complete positive-load family

At the fixed inherited anchor J=x, the constructed source-admitted curves have
positive thrust t and power p(t)=x*t+t²/x for every 0<t<=tmax. Their actual anchor
efficiency is x²/(x²+t), and its gap below 1 is less than t/x². For any requested
positive efficiency gap, the [continuum argument](../../../../successors/unit-ceiling-v1.0.1/reference.md)
therefore supplies a complete admitted curve within that gap. This proves a
supremum over the full function class, beyond the parent's finite lower witnesses.

Two whole-support checks establish the family: a closed zero-load limit and
a positive top curve. Exact source margins, a Lipschitz inequality and an ideal
load majorant then cover every positive t in between. The zero limit has power
zero at its anchor and is outside the admitted strict-positive-power class.
The 105 finite witnesses supplement that argument; sampling alone is not the
continuum proof. Every finite witness has globally strictly positive CP.

At positive thrust the ideal gate strictly exceeds J*CT, so pointwise efficiency
is less than 1. Each admitted curve has continuous efficiency on compact
positive-J support and hence an attained maximum below 1. A unit supremum over
many curves is compatible with nonattainment by every individual curve.

| Shape | Cohort | Queries | Incompatible | Strict subunit retained | Unit supremum, not attained | Unit question unresolved |
| --- | --- | --- | --- | --- | --- | --- |
| LIPSCHITZ | LOW | 72 | 45 | 14 | 13 | 0 |
| LIPSCHITZ | HIGH | 72 | 40 | 26 | 6 | 0 |
| LIPSCHITZ | POOLED | 72 | 67 | 3 | 2 | 0 |
| NONINCREASING_LIPSCHITZ | LOW | 72 | 49 | 23 | 0 | 0 |
| NONINCREASING_LIPSCHITZ | HIGH | 72 | 46 | 26 | 0 | 0 |
| NONINCREASING_LIPSCHITZ | POOLED | 72 | 70 | 2 | 0 | 0 |

For apce_10x5:LIPSCHITZ:LOW, L=1/5 and epsilon=1/200, the inherited anchor is
x=27/40. The family uses K=40/27 and tmax=33/40000. Its first actual anchor
efficiency is 6075/6086. At t=tmax/2^64, the exact efficiency is
112063970247785526067200/112063970247785526067211, still strictly below 1.
The corresponding thrust is 33/737869762948382064640000; this illustrates the
vanishing-service limit rather than an operationally useful near-unit rotor.

## Preserved refusal and versioned correction

The [original first capture](../../../../successors/unit-ceiling-v1/results/first-failure-primary-capture.json)
stopped at apce_10x5:LIPSCHITZ:LOW, L=1 and epsilon=0, because the inherited
stationary-point interval arithmetic could not resolve a closed cubic sign.
The original freeze, 30 controls, code and refusal remain unchanged. No complete
original study or audit was issued; their absent output files are not replaced
by passing placeholders.

The [deviation](../../../../successors/unit-ceiling-v1.0.1/deviation.md) records
the correction: version 1.0.1 adds exact rational/quadratic-surd sign evaluation
only after that numerical oracle is inconclusive. It proves the same conservative
cubic nonnegative at endpoints and all derivative roots. Source inputs, anchors,
classes and acceptance tolerances do not change. Ten new exact contact/sign
controls supplement the original 30. This remains exposed mathematical work,
not a new empirical confirmation or untouched holdout.

## Evidence and remaining scope

The [study](../../../../successors/unit-ceiling-v1.0.1/results/study.json),
[separate audit](../../../../successors/unit-ceiling-v1.0.1/results/audit.json),
[analysis](unit-ceiling-correction-analysis.json), [queries](unit-ceiling-correction-queries.csv),
[finite witnesses](unit-ceiling-correction-witnesses.csv) and
[complete affine supports](unit-ceiling-correction-support.csv) retain all outcomes.
Three CSV tables rejoin 13,917 rows and 167,763 cells. The audit checks 13,380
whole gate cells, 107,040 source-envelope endpoint inequalities, 21 continuous
family parameter certificates and all 105 finite positive-load witnesses.
It imports neither primary constructor nor new exact-sign code; its Bernstein
arithmetic and geometry are inherited from the separate accepted checker.
Source/cone proofs and written theory remain shared, with no formal-proof claim.

Forty successor controls pass on Python 3.11 and 3.12, as do four exact new phase
replays and four exact parent phase replays. The 28 native controls on both
runtimes, pilot/main replay, both analyses, full verifier and native FND checks
passed during this goal turn and are reused by immutable hashes. Those native
checks reaccount 3,536 sizing ledgers; their original 2% buffer hypothesis remains
unsupported. Twelve forged domain reports and 15 FND envelope tamper cases are
refused. Five dimensionless artifacts use FND-01 without changing its source.

The [owner receipt](unit-ceiling-correction-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/unit-ceiling-correction-verification.json)
bind both frozen versions, the preserved failure, exact replays and portfolio
preservation. Storage Guard reported 13.8 GiB free against its 34.0 GiB reserve
requirement at start. Existing runtimes were reused, with no installations,
environments, builds, source exports or fresh-install proof.

The 94 strict-subunit exact optima, physical losses, metrology, source rights,
specimen identity and material/RPM effects remain open. No physical efficiency
validation, native map admission, aircraft/hardware qualification or operating
authority follows. The portfolio goal remains active; recovered laptop data has
not been inspected or merged. A useful next question is how an explicit positive
service or power floor changes the ideal supremum, without treating that floor
as measured equipment data.
