# Evidence limits

The concept comparisons do not establish real aircraft performance.

## Frozen replay

[results/contracts-v2/analysis.artifact.json](results/contracts-v2/analysis.artifact.json) and [successors/anchored-curves-v1/source-binding.json](successors/anchored-curves-v1/source-binding.json) record or read historical paths. Follow the [replay guide](docs/runbooks/frozen-replay.md) for those checks. File identity alone does not establish a successful numerical rerun. Missing or restricted inputs remain subject to the [original evidence limits](SOURCES.md).

The AFS layout check flags `docs/models/decisions/` and `docs/research/2026/` and `docs/sources/`. The [frozen inputs](docs/runbooks/frozen-replay.md#current-checkout) must stay there until a separately versioned study can replace these bindings. Use [SOURCES.md](SOURCES.md) for new entries.
