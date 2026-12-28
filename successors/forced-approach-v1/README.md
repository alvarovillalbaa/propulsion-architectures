# Rest-onset approach to periodic and quasi-static response

Version `ae03/forced-approach/1.0.0`, 2026-11-22. The
[derivation](reference.md) connects the accepted whole-continuum energy
estimate to a force applied from incremental rest at any common phase.
It normalizes displacement error by the constant static K-norm amplitude,
including constant steps at zero frequency. This differs from the old
sine-only relative RMS and from instantaneous relative error.

All 1,872 old parameter rows and 5,616 budget roles remain. There are 864
unique numerical jobs, with 2,592 target certificates. The
[findings](../../docs/results/2026/11-22/forced-approach-findings.md) retain
5,148 periodic-approach and 2,571 quasi-static sufficient all-future bounds.
Of the quasi-static bounds, 1,455 lie in the inherited declared 1D domain;
871 remain outside it and 245 remain numerical benchmarks. No old label
or source outcome changes. Unavailable bounds are not physical failures.

First capture/audit, both complete Python 3.11/3.12 replays, 28 controls per
runtime, 32 complete-report refusals and ten FND artifacts pass. Four exact
tables retain 10,944 rows/110,880 cells. The
[owner receipt](../../docs/results/2026/11-22/forced-approach-verification.json)
records numerical evidence and preservation.

Use `study.py capture|replay --freeze-sha256 HASH` and
`audit.py capture|replay --freeze-sha256 HASH --study-sha256 HASH`, adding
`--audit-sha256 HASH` on audit replay. Frozen mathematics, first outcomes
and the [protocol](protocol.json) remain immutable. These are sufficient
model horizons, not optimal or physically calibrated settling times.
