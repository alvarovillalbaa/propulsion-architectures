# Two-field rotating shear model v1

This successor tests shear flexibility relative to the preserved
[Rayleigh model](../blade-rayleigh-v1.0.1/README.md). Read
[protocol](protocol.json) and [derivation](reference.md). Displacement and
section rotation are independent;root displacement slope is free. Compatible
Hermite/P2 fields retain the Rayleigh zero-shear subspace and use full integration.

Three authored Poisson ratios give27 FE crossing cases and27 independent
complete spectra. The central ratio repeats all60 parent response conditions;
the others repeat12 center conditions each.84 unit-force conditions produce
252 FE and252 independent forced solves.1N/50N alternatives are derived scalings.
All source values,negative findings and formal out-of-regime fields remain.

```sh
python -B -m unittest discover -s successors/blade-shear-v1/tests/unit
python -B successors/blade-shear-v1/study.py seal
python -B successors/blade-shear-v1/study.py capture --freeze-sha256 FREEZE
python -B successors/blade-shear-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-shear-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-shear-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use existing runtimes without installation. Seal/capture/audit are exclusive
first attempts;replays are read-only. A scientific correction after freeze
requires a successor and deviation. No physical identification of shear inputs,
loads or damping,continuum error certification,strength,fatigue or operation is
established. The earlier EB continuum-count theorem stays with its own operator.
