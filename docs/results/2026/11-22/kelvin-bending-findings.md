# Material-rate bending changes the static-accuracy boundary

Version `ae03/kelvin-bending/1.0.0`, 2026-11-22. The portfolio goal remains
active. This work extends the same authored continuum beam; it adds no
measurement, independent specimen or calibrated material coefficient.

The [derivation](../../../../successors/kelvin-bending-v1/reference.md)
uses C=alpha M+tau K0, with K0 the elastic bending form alone. Spin contributes
conservative geometric stiffness to K=K0+Omega^2 G; treating tau K as material
viscosity would also damp that geometric term. We use that total-stiffness
Rayleigh model only as an auxiliary comparison. The actual spinning material
operator generally does not share the undamped eigenbasis.

Weighted Cauchy gives a relative centrifugal form bound eta<1 from a new exact
piecewise-cubic integral. A resolvent identity then bounds the material error
relative to the Rayleigh reference, without assuming commuting operators.
The 17 source operator/speed pairs require no new eigenvalue solve. At zero
spin the comparison is exact; at zero tau it reproduces every old mass-damping
interval and all 1,872 old decisions exactly.

All 26 source views, 156 forcing queries and four old alpha cards are retained.
Each of the three tau cards covers 1,872 budget roles. Alpha is in 1/s, tau in
seconds, and the relative K-energy norm budgets are 1%, 5% and 10%. Parameter
intervals describe hypothetical constant systems; they are not temporal
modulation, measured uncertainty or independently chosen modal losses.

| Viscosity time tau, s | Robust all-pair certificates | Every-pair uniform refutations | Some-pair uniform refutations | Unresolved | Old separation boundary |
| --- | --- | --- | --- | --- | --- |
| 0 | 1036 | 404 | 19 | 5 | 408 |
| [0.00001, 0.001] | 947 | 184 | 680 | 61 | 0 |
| [0.001, 0.01] | 852 | 848 | 172 | 0 | 0 |

The lower positive card loses 89 old robust certificates in this broader
parameter family: 50 become some-pair refutations and 39 become unresolved.
Of those 89 roles, 55 have the old within-declared-1D-domain label, 31 are
outside that domain and three are numerical-benchmark roles. The higher card
loses 184: 50 become every-pair and 134 some-pair refutations. Their old domain
labels are respectively 110 within, 64 outside and ten numerical benchmarks.
An unresolved bound is not a demonstrated failure. No old mass-only outcome
is rewritten, and a uniform refutation means an offending spatial load exists,
not that every inherited aerodynamic pattern fails.

There is also a new infinite-mode obstruction. In the K form space, normalized
mass and geometric stiffness are compact, so the material phasor-error operator
is a scalar multiple of identity plus a compact operator. This gives

    uniform squared error >= nu^2*tau^2/(1+nu^2*tau^2).

The floor concerns the supremum over spatial loads. It is not a lower bound
for every load. Positive tau gives imaginary coercivity, hence an invertible
material phasor operator at any positive forcing frequency, including above
the old first-mode separation boundary. The 272 new parameter roles there
retain their inherited spectral labels separately. Across their 816 budget
roles, the lower card gives 32 every-pair and 376 some-pair floor refutations;
the higher card gives 408 every-pair floor refutations. Thus no formerly
unavailable positive-viscosity role is silently omitted or admitted as accurate.
The tau=0 card retains all 408 old not-below-first-mode budget labels.

Across the complete cohort there are 880 every-pair floor refutations and
1,868 some-pair floor refutations. These counts overlap: every-pair implies
some-pair. They are sufficient obstructions, not additional disjoint cases.
The infinite-mode floor belongs to the written Euler-Bernoulli continuum.
Physical high-mode shear, rotary inertia, dispersion and forcing bandwidth
may change its applicability; it is not an identified minimum rotor error.

All 1,872 new rows and 5,616 decisions survive canonical byte replays in
Python 3.11.16 and 3.12.14. A separate audit uses normalized phasors,
Fubini-reordered integration and binary-search square roots at 112 bits to
check all 17 form integrals and 3,472 interval containments. Twenty-nine T1/T2
controls per runtime include an explicit noncommuting block with an infinite
compact tail and resonance-extension checks. Source, Fraction and written
continuum theory remain shared; no formal proof assistant or independent
physical review is asserted.

Twenty-seven mutated complete records are rejected by actual full domain
audits. Eight derived FND artifacts pass 24 generic hash/producer/unit refusals
and three source-graph/evidence-class refusals. Three complete CSV tables
retain 7,505 rows and 80,615 cells. Nine native checks preserve 28 unit tests
per runtime, 272 pilot/3,264 main attempts, all 3,536 sizing ledgers, 30,400
independent Decimal intervals and 45 FND envelopes. The earlier buffer result,
benchmark discrepancies, failed protocols and first outcomes remain unchanged.

The [primary model paragraph](https://arxiv.org/pdf/2104.08025), page 1,
equation (1), supplies context for a viscous bending moment. Its geometry,
coefficients, controller and results were not imported. No physical damping,
material ranking, actual load error, initial transient, settling time, stress,
fatigue, life, rotor stability, native admission or operating authority follows.
Independent constitutive damping and geometry/load/bandwidth evidence remain
necessary before physical transfer.

Storage Guard fails without exception. New evidence stays within the 16 MiB
cap, with no new environment, dependency, worktree, database, empirical body,
source-tree copy, hardware, publication or recovered-laptop merge. Source
export and fresh installation remain pending.

Canonical [study](../../../../successors/kelvin-bending-v1/results/study.json),
[audit](../../../../successors/kelvin-bending-v1/results/audit.json),
[analysis](kelvin-bending-analysis.json), [owner receipt](kelvin-bending-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-22/kelvin-bending-verification.json).
