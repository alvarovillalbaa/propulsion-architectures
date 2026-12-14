# Intermittent Kelvin–Voigt damping

AE-03 extends the fixed-spin homogeneous beam proof to fragmented
windows of sufficiently strong damping. Both coefficients can
vanish off the active set. An explicit witness gives decay for any
active fraction strictly above one half under the registered
piecewise-constant history assumption.

- [Proof and scope](reference.md)
- [Frozen protocol](protocol.json)
- [Complete study](results/study.json)
- [Arithmetic audit](results/audit.json)
- [Findings](../../docs/results/2026/11-24/intermittent-viscosity-findings.md)

From this directory, pass the freeze digest from the
[owner verification](../../docs/results/2026/11-24/intermittent-viscosity-verification.json)
in `INTERMITTENT_VISCOSITY_FREEZE_SHA256`.

```sh
python3 -B run.py replay --freeze-sha256 "$INTERMITTENT_VISCOSITY_FREEZE_SHA256"
```
