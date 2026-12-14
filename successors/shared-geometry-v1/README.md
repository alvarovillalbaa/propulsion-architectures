# Shared-geometry-v1

This AE03 successor propagates shared span,thickness,chord and hub-radius
errors through the exposed2P/3P crossing frequencies and a separate
nonrotating torsion frequency. It extends the
[parent information study](../torsion-observation-v1/README.md),whose Q
scenarios held parent flap geometry fixed. No earlier source or result changes.

[Derivation](reference.md) separates exact scale invariance from local shape
sensitivity. [Protocol](protocol.json) registers authored geometry sets,72
local boxes and32 fresh numerical derivative-control spectra. Baseline parent
vectors remain exposed reuse. No material property is identified from data.

Offline stdlib commands from this directory:

```sh
python3.12 -B study.py seal
python3.12 -B study.py capture --freeze-sha256 HASH
python3.12 -B study.py audit --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3.12 -B study.py audit-replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

First claims and reports are exclusive. Frozen changes require a successor
and deviation record. [Development](development.json) uses distinct authored
fixtures;[source bindings](source-contract.json) retain raw upstream identity.
No new environment,physical test,flight operation or material qualification.
