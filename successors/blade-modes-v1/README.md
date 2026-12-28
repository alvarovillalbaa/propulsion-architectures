# Centrifugally prestressed flap modes v1

Last updated: 2026-11-17

This AE-03 successor studies the first three free flap frequencies of the
preserved straight uniform beam on13 authored speeds0..3000RPM. It extends the
static energy model with consistent translational mass and compares independent
Hermite and global-polynomial Ritz approximations. Read the [derivation](reference.md),
[protocol](protocol.json), [matrix](matrix.json) and [source bindings](source-contract.json).

The old50N transverse loads are omitted deliberately; modal amplitude is
arbitrary and no normalized shape is an operating displacement/stress.
1P/2P/3P are authored reference lines. Their finite-basis crossing intervals
are no physical resonance, fatigue, rotor-readiness or safe-operation verdict.
No torsion/lag, shear/rotary inertia, forcing, damping or aerodynamic coupling
is solved. Numerical agreement supplies no rigorous continuum error bound.

Using an existing Python3.11+ runtime from this directory:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Inspect each raw digest before the next action. First capture and audit claims
are exclusive and survive failure/interruption. Never remove one to retry;
postfreeze correction requires a successor/deviation with original evidence
preserved. All13 case/39 mesh slots and117 FE eigenpairs remain observable.
The independent audit retains52 polynomial solves and156 eigenpairs.
No new package, environment, network runtime or source export is required.
FND checking proves envelope/integrity only; physical validation remains absent.
