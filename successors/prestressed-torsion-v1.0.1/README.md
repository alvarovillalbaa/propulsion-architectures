# Quasistatic prestressed torsion v1.0.1

This version corrects only floating-point trial-projection summation. The
[original v1](../prestressed-torsion-v1/README.md) scientific audit passes, but
its Python 3.11 byte replay fails. Python 3.12 changed the built-in float sum
algorithm; this successor uses math.fsum explicitly. Original first bytes and
the failed replay remain preserved. Physics, inputs, audit and tolerances are
unchanged; reused cases are not new confirmation.

This successor adds tension-torsion and cubic elastic rigidity to the
[isolated centrifugal section-torsion model](../spinning-torsion-v1/README.md).
It eliminates axial strain quasistatically under a prescribed **reference**
centrifugal dead-load field, solves static pitch, and bounds the first torsional
frequency about that equilibrium. Axial inertia and load feedback from extension
remain absent. This is not a complete spinning-blade or axial-dynamics model.

The [derivation](reference.md) gives the reduced energy, monotone cubic law,
continuous residual/frequency bounds and the separate small-normal-strain
screen. The same 36 exposed nu/speed/pitch conditions are reused; no new
observation, fitted parameter, validation holdout or qualified operating point
is introduced. All parent protocols, first outcomes and failures remain intact.

Primary Picard and spectral-shooting estimates use two profile meshes. The
reference uses a continuous monotone-law residual, exact section identities,
midpoint derivative bounds and a three-sine Rayleigh/Temple frequency enclosure.
A separate initial-flux BVP provides a numerical control. The inherited
authored strain threshold can fail even when the mathematical model is solved.

The [protocol](protocol.json), [source bindings](source-contract.json),
[deviation](deviation.json) and [T1/T2 controls](development.json) are frozen
before evaluation. First capture and audit writes are exclusive.

```sh
python3 -B successors/prestressed-torsion-v1.0.1/study.py seal
python3 -B successors/prestressed-torsion-v1.0.1/study.py capture --freeze-sha256 SHA
python3 -B successors/prestressed-torsion-v1.0.1/study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/prestressed-torsion-v1.0.1/study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/prestressed-torsion-v1.0.1/study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

Use standard-library execution and existing read-only runtimes under the failed
Storage Guard. No environment/dependency installation, source export, fresh
installation, publication, physical material calibration or operation follows.
