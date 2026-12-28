# Graded refinement of rotating endpoint enclosures

Version `ae03/graded-rotating/1.0.0`,2026-11-20.

This successor refines the151unresolved parent width diagnostics while retaining
all120case/cap/speed views and every inherited class/domain label. It uses exact
outboard grading and stops each operator/speed chain only when all its available
endpoint widths reach1%,or the registered maximum level is exhausted.

The [deviation](deviation.md) records post-exposure design. The
[protocol](protocol.json) and [derivation](derivation.md) distinguish the nested
graded family from the older uniform grid and retain all computed levels.
Numerical routines are reused from exact hash-pinned parent bytes,without source
copies or changes. Primary and audit share those inherited arithmetic/APIs;
source construction,graded controllers and elimination direction differ.

See [study](results/study.json),[audit](results/audit.json),
[operator catalogue](results/operators.json),
[findings](../../docs/results/2026/11-20/graded-rotating-findings.md) and
[verification](../../docs/results/2026/11-20/graded-rotating-verification.json).

```sh
python3 -B -m unittest discover -s successors/graded-rotating-v1/tests/unit
python3 -B successors/graded-rotating-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/graded-rotating-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use exact pins from owner verification. No installation,network request,source
export or fresh environment is needed. Results remain bounds of the same authored
fixed-geometry static operator,without physical uncertainty,material calibration,
native/consumer,rotor or aircraft admission. No hardware,publication,operating
authority or recovered-laptop merge;source export/fresh installation stay storage-gated.
