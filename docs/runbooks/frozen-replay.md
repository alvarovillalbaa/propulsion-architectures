# Replay frozen studies

Use the [current source register](../../SOURCES.md) for new work. A frozen verifier may also check old documentation paths, instructions or report hashes. The [pre-migration revision](https://github.com/alvarovillalbaa/propulsion-architectures/tree/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef) preserves those names and bytes together. The original source references in JSON are relative to that revision.

## Current checkout

Keep the 11 files below byte-identical at their registered paths. For example, [this study record](../../successors/anchored-curves-v1/source-binding.json) pins [docs/sources/README.md](../../docs/sources/README.md). Only [SOURCES.md](../../SOURCES.md) tracks new sources. Treat the paths below as study inputs. A change to a bound file requires a separately versioned study.

- [AGENTS.md](../../AGENTS.md)
- [docs/models/decisions/scope.md](../../docs/models/decisions/scope.md)
- [docs/references/acceptance.md](../../docs/references/acceptance.md)
- [docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md](../../docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md)
- [docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md](../../docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md)
- [docs/sources/01-research-method.md](../../docs/sources/01-research-method.md)
- [docs/sources/02-interface-contracts.md](../../docs/sources/02-interface-contracts.md)
- [docs/sources/AE-03-propulsion-architectures.md](../../docs/sources/AE-03-propulsion-architectures.md)
- [docs/sources/README.md](../../docs/sources/README.md)
- [reports/thesis.md](../../reports/thesis.md)
- [successors/pressure-conditioning-v1/README.md](../../successors/pressure-conditioning-v1/README.md)

The archive is useful for comparisons with the original publication. It cannot supply any owner files that were omitted from publication.

## Export the historical layout

From a clone containing the revision below, run this in a shell with pipeline error checking. Use a fresh directory with room for the export. For a shallow clone, fetch the revision first or use the [matching source archive](https://github.com/alvarovillalbaa/propulsion-architectures/archive/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef.tar.gz).

~~~sh
set -eo pipefail
revision=bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef
test "$(git rev-parse "$revision^{tree}")" = "80a33623840bae67db7e3af4080efa3389a3144b"
stage=$(mktemp -d)
git archive --format=tar --prefix=propulsion-architectures/ "$revision" | tar -xf - -C "$stage"
cd "$stage/propulsion-architectures"
~~~

Use the [commands at that revision](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/README.md) inside the export. For commands requiring Git history, use a separate clone at the same revision. Supply only authorized sibling inputs at the revisions specified by the study. A published derivative cannot replace a required original. Stop on any missing input or digest mismatch. Keep new output separate from the archived receipts.

## Input locations

Each row identifies the original path, the current file and its SHA-256. The full Git archive was checked against all 2,623 tracked entries in the revision. The check covers the published tree only.

| Original | Current | SHA-256 |
| --- | --- | --- |
| [docs/models/decisions/scope.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/models/decisions/scope.md) | [docs/models/decisions/scope.md](../../docs/models/decisions/scope.md) | eb8be84c01b0de280d737eadede0639b91257e8f8cda90ded3d31a88bc730bb5 |
| [docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md) | [docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md](../../docs/research/2026/2026-11-17/6061-fatigue-source-readiness-v1.md) | 0789841ec766736840126e165b96fa64192a43536836271dec8d207a0c035601 |
| [docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md) | [docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md](../../docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md) | 8eb95d33a82354abf7ab7769352ef41d53136eb21ebb469bc04f9386b076d199 |
| [docs/sources/01-research-method.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/01-research-method.md) | [docs/sources/01-research-method.md](../../docs/sources/01-research-method.md) | 4b81599ed7548e9200e8efd3319737c00a8a6ad8f9478b28cfb0787c1cd59d8e |
| [docs/sources/02-interface-contracts.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/02-interface-contracts.md) | [docs/sources/02-interface-contracts.md](../../docs/sources/02-interface-contracts.md) | 0f63455ea2dc622dcb3ea37f90b3dc419acb79120f09c9a920577dc908d68499 |
| [docs/sources/AE-03-propulsion-architectures.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/AE-03-propulsion-architectures.md) | [docs/sources/AE-03-propulsion-architectures.md](../../docs/sources/AE-03-propulsion-architectures.md) | 3f1d4ae7f795f0d3ca92d574ca9ae9169f11b9f5d428c48eafc2cc877f973d1d |
| [docs/sources/README.md](https://github.com/alvarovillalbaa/propulsion-architectures/blob/bc4cafc1d7ea93d91138bc42209a8b7ec82bdaef/docs/sources/README.md) | [docs/sources/README.md](../../docs/sources/README.md) | 4ca582d8cdf3164d00e89484337f2407fa0df7cbb8520e5dbe93c6afe693e7df |
