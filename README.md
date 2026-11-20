# propulsion-architectures

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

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
PYTHONPATH=src python3.12 scripts/study.py replay pilot
PYTHONPATH=src python3.12 scripts/study.py replay main
PYTHONPATH=src python3.12 scripts/analyze.py main --check
PYTHONPATH=src python3.12 scripts/diagnostics.py --check
PYTHONPATH=src python3.12 scripts/export.py --check
PYTHONPATH=src python3.12 scripts/verify.py
PYTHONPATH=src python3.12 scripts/check_source_export.py --python python3.11
git diff --check
```

The authoritative frozen v2 study completed 3,264 evaluations across 96 profiles: 2,240
conditional and 1,024 infeasible. Buffer optimization did not meet its 2% mass
improvement threshold. See the [thesis](reports/thesis.md),
[acceptance map](docs/references/acceptance.md) and [source register](docs/sources/README.md).
All frontiers, paired effects, break-even brackets and technology thresholds
are in `results/main-v2/analysis.json`. Portable system cards are in
`examples/system-cards-v2.json`; their required applicability checks remain explicit.

The [model reference](docs/references/model.md) defines every boundary and API.
The [original spec](docs/sources/AE-03-propulsion-architectures.md) owns scope.
Source facts are separate from invented component maps and chosen mission
segments. Local Storage Guard fails its reserve; no new environment is installed.
Human research review is deferred by the explicit user instruction. Code and
documents are delivered privately with no redistribution license assigned.

FND-01 exchange checking requires its released validator and pinned validation
packages, already available read-only in the development machine. Run with a
compatible existing Python interpreter, without installing anything:

```sh
PYTHONPATH=src python scripts/check_contracts.py --contracts-repo ../research-contracts
```

Runtime and standalone examples need no FND-01 checkout. Pilot/main outcomes and
freezes are immutable. Future experiments use a new version and preserve prior
results. The current runner only provides the already frozen pilot/main IDs;
`freeze` or `run` refuses to overwrite existing records. Version 0.1.1 corrects
instantaneous buffer peak-power sizing. The superseded v1 source and outcomes
remain unchanged and replayable in `experiments/history/v1-source.tar.gz`.
Current commands select v2; the source-export check replays both lineages.
