# Replay frozen studies

## Current checkout

From the repository root, use Python 3.11 or later with the standard library. The [v2 study](../../successors/source-layout-v2/README.md) checks the full published inventory. The stage command verifies it again while writing a new directory. No Git history, credentials or network access are needed for this step.

~~~sh
python3 -B successors/source-layout-v2/study.py replay
python3 -B successors/source-layout-v2/test_controls.py
work=$(mktemp -d)
python3 -B successors/source-layout-v2/study.py stage "$work/propulsion-architectures" && cd "$work/propulsion-architectures"
~~~

Use the [original commands](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/README.md) inside the export. Stop on any error. Keep outputs separate from archived results. A frozen command that reads Git history needs a separate clone at [the original revision](https://github.com/alvarovillalbaa/propulsion-architectures/tree/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef) with tree `80a33623840bae67db7e3af4080efa3389a3144b`. Supply any authorized sibling repositories or original owner records at their specified revisions. A public projection cannot replace an original.

## Bound inputs

The [complete mapping](../../successors/source-layout-v2/bindings.json) also covers earlier publication moves and exact snapshots of edited files. Each row below opens the original and the corresponding input in this revision. Update the [live source register](../../SOURCES.md) separately.

| Published name | Current input |
| --- | --- |
| [AGENTS.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/AGENTS.md) | [successors/source-layout-v2/originals/AGENTS.md.snapshot](../../successors/source-layout-v2/originals/AGENTS.md.snapshot) |
| [docs/models/decisions/scope.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/models/decisions/scope.md) | [docs/decisions/scope.md](../../docs/decisions/scope.md) |
| [docs/references/acceptance.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/references/acceptance.md) | [successors/source-layout-v2/originals/docs/references/acceptance.md.snapshot](../../successors/source-layout-v2/originals/docs/references/acceptance.md.snapshot) |
| [docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md) | [docs/results/2026/11-17/6061-fatigue-source-readiness-v1.md](../../docs/results/2026/11-17/6061-fatigue-source-readiness-v1.md) |
| [docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md) | [docs/results/2026/11-17/pressure-conditioning-boundary-v1.md](../../docs/results/2026/11-17/pressure-conditioning-boundary-v1.md) |
| [docs/sources/01-research-method.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/01-research-method.md) | [docs/provenance/01-research-method.md](../../docs/provenance/01-research-method.md) |
| [docs/sources/02-interface-contracts.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/02-interface-contracts.md) | [docs/provenance/02-interface-contracts.md](../../docs/provenance/02-interface-contracts.md) |
| [docs/sources/AE-03-propulsion-architectures.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/AE-03-propulsion-architectures.md) | [docs/provenance/AE-03-propulsion-architectures.md](../../docs/provenance/AE-03-propulsion-architectures.md) |
| [docs/sources/README.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/README.md) | [docs/provenance/original-register.md](../../docs/provenance/original-register.md) |
| [reports/thesis.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/reports/thesis.md) | [successors/source-layout-v2/originals/reports/thesis.md.snapshot](../../successors/source-layout-v2/originals/reports/thesis.md.snapshot) |
| [successors/pressure-conditioning-v1/README.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/successors/pressure-conditioning-v1/README.md) | [successors/source-layout-v2/originals/successors/pressure-conditioning-v1/README.md.snapshot](../../successors/source-layout-v2/originals/successors/pressure-conditioning-v1/README.md.snapshot) |
