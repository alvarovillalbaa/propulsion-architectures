# Isolated centrifugal section-torsion model v1

This successor closes the static twist before computing the first torsional
frequency of a uniform radial rectangle with prescribed root pitch. It adds
the centrifugal moment of the section to the earlier **stationary** torsion
observable. The [derivation](reference.md) states the deliberately reduced
elastic model and the continuum error bounds. It is not coupled rotor dynamics.

The 36 exposed conditions combine three inherited authored isotropic ratios,
four authored rotational speeds and three root pitches. Geometry, E/density
and the admitted 128-term Saint-Venant J interval remain inherited inputs.
No experimental record, parameter fit, material allowable or hardware claim
is introduced. The earlier stationary and shared-geometry results are immutable.

Primary Picard profiles at two meshes and RK4 eigenvalue shooting are numerical
estimates. The separate audit uses a continuous contraction residual and
Rayleigh/Temple first-eigenvalue bounds, plus independent initial-slope BVP
shooting as a numerical control. Both continuum bounds are conditional on the
written model and trusted directed arithmetic; they do not bound physical error.

The [protocol](protocol.json), [source contract](source-contract.json),
[deviation](deviation.json) and [development controls](development.json) are
sealed before fresh evaluation of registered cases. Capture/audit create
exclusive first claims; replay cannot replace them.

```sh
python3 -B successors/spinning-torsion-v1/study.py seal
python3 -B successors/spinning-torsion-v1/study.py capture --freeze-sha256 SHA
python3 -B successors/spinning-torsion-v1/study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/spinning-torsion-v1/study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/spinning-torsion-v1/study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

Only standard-library execution and existing read-only runtimes are allowed
under the failed Storage Guard. No new installation, export, fresh-install
claim, publication, aerodynamic forcing, fatigue prediction or operation follows.
