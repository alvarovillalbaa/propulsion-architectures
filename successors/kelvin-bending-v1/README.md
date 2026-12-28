# Material-rate bending viscosity

Last updated: 2026-11-22

Version `ae03/kelvin-bending/1.0.0`. This separately registered successor
extends the unchanged continuum beam with C=alpha M+tau K0. K0 contains
elastic bending alone; centrifugal stiffness is not dissipative.

The [protocol](protocol.json) crosses all 624 old mass-damping rows with three
authored viscosity-time cards, preserving 26 source views, 156 queries and
5,616 budget roles. The [derivation](reference.md) uses a Rayleigh comparison
and a noncommuting form defect, plus an infinite-mode error floor. The
[findings](../../docs/results/2026/11-22/kelvin-bending-findings.md) retain
2,835 robust certificates, 1,436 every-pair and 871 some-pair uniform
refutations, 66 unresolveds and 408 unchanged mass-only separation exclusions.
The two positive-viscosity cards resolve all their 816 formerly unavailable
budget roles by floor refutations. All 1,872 old mass-only decisions and exact
intervals reproduce. Source cases are reused, not new physical observations
or independent confirmation.

Run the tests before freezing; after freezing, `study.py capture` and
`audit.py capture` require the exact external freeze and study hashes.
Replays compare complete canonical records. Both full Python 3.11/3.12
replays, separate Fubini/112-bit arithmetic audits, 29 controls per runtime,
27 complete-record refusals and native checks pass. No material coefficient,
initial transient, rotor qualification or native admission is inferred.
