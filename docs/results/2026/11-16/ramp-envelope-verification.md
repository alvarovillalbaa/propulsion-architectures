# AE-03 exploratory ramp-power correction verification

2026-11-16. New calculations live in
[the isolated successor](../../../../successors/ramp-envelope-v1/README.md).
The original runtime, tests, protocols, outcomes and bound model reference remain
unchanged. This is an exploratory software correction after viewing the original
study outcomes, not a fresh confirmatory study or physical validation.

The [diagnostic receipt](ramp-envelope-v1.json) binds exact source hashes and
reproduces a 30 s declining first shaft-power ramp. At zero initial FC output,
its 144,880.093 W buffer requirement exceeds the legacy midpoint estimate of
107,525.122 W by 37,354.971 W. Bounds agree for that fixture at all five tested
step sizes. The original solver's estimate approaches this value as its step
shrinks; the successor encloses the required power without relying on that
coarse midpoint estimate.

Checks run successfully with existing Python 3.12:

- Seven successor test methods, covering Decimal startup, exact piecewise-linear
  controller comparisons, rising/falling demands, discontinuities, saturation,
  nonmonotone efficiency-map knots, refinement, rejection, input/model hashing
  and proof boundaries.
- All 28 unchanged legacy unit tests.
- `scripts/verify.py`: all 3,536 frozen sizing ledgers and exact source bindings.
- `scripts/study.py replay pilot` and `replay main`: 272 and 3,264 scheduled
  outputs reproduced with their unchanged discrete outcomes and float tolerance.
- `scripts/analyze.py main --check`, `scripts/diagnostics.py --check`, and
  `scripts/export.py --check`.
- `git diff --check`.

The new screen provides power bounds and power-only sizing. It withholds energy,
thermal and complete system feasibility; it cannot certify a corrected installed
system. The frozen study and its comparative conclusions have not been reissued.
No dependencies, environment, providers or physical experiment were used.
Fresh installation, hosted CI, GitHub publication, and a new gitless source
distribution were not verified. The existing HEAD-based source-export command
would omit these uncommitted successor files, so it is not evidence for them.
