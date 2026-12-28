# Blade-identifiability-v1

This AE03 successor asks what the frozen2P/3P crossing frequencies can reveal
about material properties. [Derivation](reference.md) distinguishes the exact
E/G/rho scaling ambiguity and G/shear-factor ambiguity from local conditioning
of two parameter groups. [Protocol](protocol.json) fixes18 FE reconstructions,
18 independent spectra and8 finite-difference spectra before calculation.

The same geometry,partial NASA E/rho reference and three authored Poisson
ratios are exposed model inputs,not measured identification. Exact rational
linearized error boxes do not give a continuum or physical confidence bound.
No material,load,damping,strength,fatigue or rotor qualification is inferred.

Run from this directory with raw external hashes:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims/outputs are exclusive and immutable. Scientific corrections need
a successor and deviation. [Development evidence](development.json) and the
[raw upstream closure](source-contract.json) preserve the source boundary.
Execution is offline stdlib;no new environment or installation is required.
