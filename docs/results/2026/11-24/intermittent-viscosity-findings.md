# Intermittent material viscosity and beam energy

In the fixed-spin bending model, homogeneous energy decays uniformly
when the damping coercivity clears its specified floor for **strictly
more than half of each 250 ms window**. Both the mass-proportional
term and the material viscosity can reach zero. The active time can
be split into arbitrarily short pieces under the locally finite
piecewise-constant history assumption. The constructive certificate
covers all finite-energy initial states and keeps the coupling
between elastic and centrifugal stiffness.
[Proof](../../../../successors/intermittent-viscosity-v1/reference.md)

The floor uses the parent lower-corner bound on
(alpha+	aueta), where (eta) is a pinned lower bound for
elastic stiffness relative to mass. Peak coefficients stay at the
parent limits. At 51%, 60%, 75% and 90% active time, each of the 136
viscosity families has certified times. The cohort includes 34
pure-viscosity families. At 50% the present bound leaves every
viscosity target inconclusive.
[Protocol](../../../../successors/intermittent-viscosity-v1/protocol.json)

| Minimum active fraction | Minimum sufficient half-energy time (s) | Median (s) | Maximum (s) |
| --- | ---: | ---: | ---: |
| 51% | 81.5 | 241.75 | 7,319,765.75 |
| 60% | 1 | 2.5 | 68,894 |
| 75% | 0.25 | 0.50 | 13,779.25 |
| 90% | 0.25 | 0.25 | 6,151.75 |

Each entry summarizes sufficient times across 208 inherited views.
The near-half conditions can yield very conservative times, especially
in weak pure-viscosity families. The upper end at 51% is about 85
days. The proof covers every later time once the specified threshold
is reached. The same ledger also gives the times for (2^{-10}) and
(2^{-20}) of initial energy.

All 204 inherited families, 312 views and 936 energy targets remain.
The 624 viscosity target roles comprise 360 declared-domain, 216
outside-domain and 48 numerical benchmark roles. The four positive-duty
cases yield **2,496 sufficient times**. The 624 half-duty cases retain
their inconclusive outcomes. The separate audit verifies 2,584
quadratic-form certificates, including 544 positive constructive
witnesses, and checks 405 states of an authored noncommuting
two-coordinate fixture. The full reports replay exactly on Python
3.11 and 3.12.
[Complete study](../../../../successors/intermittent-viscosity-v1/results/study.json) ·
[Audit](../../../../successors/intermittent-viscosity-v1/results/audit.json) ·
[Owner verification](intermittent-viscosity-verification.json)

Physical damping histories, sharper or necessary duty thresholds,
arbitrary measurable degeneracy, forced response and rotor
qualification remain open.
