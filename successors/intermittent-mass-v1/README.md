# Intermittent mass-proportional damping

This AE-03 successor computes sufficient decay of homogeneous bending
energy with a synthetic minimum integrated damping rate in every 250 ms
window. Peak rates and fixed-span stiffness bounds come from the
[variable-damping parent](../variable-damping-v1/README.md). Instantaneous
mass damping may be zero. The parent outcomes retain their original domains.

- [Proof and scope](reference.md)
- [Frozen protocol](protocol.json)
- [Complete cohort and horizon table](results/study.json)
- [Arithmetic audit and periodic diagnostics](results/audit.json)
- [Findings](../../docs/results/2026/11-24/intermittent-mass-findings.md)

From this directory, set `INTERMITTENT_MASS_FREEZE_SHA256` to the freeze
digest in the [owner receipt](../../docs/results/2026/11-24/intermittent-mass-verification.json).
The runner verifies the frozen source bindings and compares both complete
reports byte for byte.

```sh
python3 -B run.py replay --freeze-sha256 "$INTERMITTENT_MASS_FREEZE_SHA256"
```
