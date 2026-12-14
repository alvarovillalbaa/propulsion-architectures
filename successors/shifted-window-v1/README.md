# RMS windows with arbitrary start and real duration

Last updated: 2026-11-21

This additive AE-03 successor extends the accepted initial-rest undamped beam
to arbitrary observation starts and noninteger lengths. The
[protocol](protocol.json) distinguishes fixed durations from all longer real
durations; the [derivation](derivation.md) controls the actual sine-reference
denominator and supplies conservative timing cutoffs.

The [findings](../../docs/results/2026/11-21/shifted-window-findings.md) own the
outcome. Complete [study](results/study.json) and [audit](results/audit.json)
retain all old source roles, exclusions, missing values and budget uncertainties.
[Source review](source-review.md) separates this window theorem from physical
clock, forcing, damping and rotor/material qualification.

Replay with explicit hashes from the
[owner receipt](../../docs/results/2026/11-21/shifted-window-verification.json):

```sh
python3 -B successors/shifted-window-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/shifted-window-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3 -B tools/analyze_shifted_window.py --check
python3 -B tools/check_shifted_window.py negative --check
```

The old onset-aligned whole-cycle theorem remains valid in its stated domain.
No actual minimum duration, sharp phase supremum, material life or physical
operating authority is established by the new conservative bounds.
