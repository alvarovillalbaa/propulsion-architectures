# Rotating Rayleigh flap model v1.0.1

The preserved [v1 first audit](../blade-rayleigh-v1/results/independent.json)
fails four crossing-location comparisons on the16-element mesh. This successor
keeps the1e-7 tolerance and uses32/64/128 elements for the18 crossing cases.
The216 FE and216 polynomial response solves retain their original16/32/64
response meshes, matched conditions and gates. See [deviation](deviation.json),
[protocol](protocol.json) and [model reference](reference.md).

The underlying frozen v1 engine is reused read-only. Full Rayleigh includes
both sectional rotary mass and negative spin stiffness; mass-only is an
intentionally incomplete energy ablation. Physical loading/damping,continuum
errors,shear,rotor coupling,aeroelasticity,strength and operation remain open.
Prior Euler-Bernoulli continuum-count claims are not transferred.

```sh
python -B -m unittest discover -s successors/blade-rayleigh-v1.0.1/tests/unit
python -B successors/blade-rayleigh-v1.0.1/study.py seal
python -B successors/blade-rayleigh-v1.0.1/study.py capture --freeze-sha256 FREEZE
python -B successors/blade-rayleigh-v1.0.1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-rayleigh-v1.0.1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-rayleigh-v1.0.1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Seal/capture/audit are exclusive first attempts. Replay is read-only. Use an
existing runtime; no installation is needed. Frozen source and both first-outcome
lineages remain; any later scientific correction needs another successor.
