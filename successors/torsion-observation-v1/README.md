# Torsion-observation-v1

AE03 adds a separate nonrotating torsional observable to the exposed2P/3P
crossing-information study. It evaluates a Saint-Venant section and its
independent Prandtl Fourier solution,then propagates reading and geometry/model
factor errors through an augmented local inverse. [Protocol](protocol.json)
and [equations/source scope](reference.md) distinguish model predictions from
measurements,global material scale and remaining section/model ambiguities.

No frozen parent mechanics or results are changed. The
[parent identifiability study](../blade-identifiability-v1/README.md) remains
the source of crossing derivatives; no new rotating eigen experiment is claimed.
No E,G,rho,nu,allowable or physical confidence region is identified.

Run from this directory with external raw hashes:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims/outputs are exclusive. Corrections require a successor/deviation.
[Development evidence](development.json) uses disjoint pseudo-inputs before
the registered matrix. The [upstream closure](source-contract.json) preserves
producer versions and first outcomes. Offline stdlib only,no new installation.
