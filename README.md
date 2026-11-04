# propulsion-architectures

Last updated: 2026-11-04

AE-03: offline propulsion-chain accounting for five shaft-driven branches:
battery electric, conventional fuel combustion, conditional compatible SAF,
hydrogen fuel-cell electric with a buffer, and conceptual hydrogen combustion.
Supply your own versioned hypothetical cards and common mission profile to obtain
mass/volume ledgers, source energy, heat, reserve use and explicit constraints.
This release is a synthetic sensitivity workbench, not an aircraft or fuel approval.

Python 3.11–3.12, standard library only; no installation:

```sh
PYTHONPATH=src python3.12 -m propulsion_architectures evaluate examples/evaluate.json
PYTHONPATH=src python3.12 -m propulsion_architectures optimize-buffer examples/optimize-buffer.json
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
```

The [model reference](docs/references/model.md) defines every boundary and API.
The [original spec](docs/sources/AE-03-propulsion-architectures.md) owns scope.
Source facts are separate from invented component maps and chosen mission
segments. Local Storage Guard fails its reserve; no new environment is installed.
Human research review is deferred by the explicit user instruction. Code and
documents are delivered privately with no redistribution license assigned.
