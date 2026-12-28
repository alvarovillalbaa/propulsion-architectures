# Postcapture analysis tools

`analyze_delivered_coolant.py` reads the already frozen delivered-coolant v1
result and checks or exports its derived tables. Its canonical command is:

```sh
python3 -B tools/analyze_delivered_coolant.py --check
```

The file was moved byte-for-byte from `scripts/` on 2026-11-18, preserving its
mtime and repository owner. Both directories have the same depth, so its
`ROOT = Path(__file__).resolve().parents[1]` and payload/output paths are unchanged.
The [relocation record](../docs/results/2026/11-18/native-replay-restoration-relocation.json)
binds both paths, bytes and timestamps. Historical command receipts retain the
old path and remain historical; use this path for current execution.

Legacy native studies freeze every `scripts/*.py` file. Keeping this later
analysis utility here restores that original inventory without changing its
guard, protocols, numerical code or inputs. This directory is not a route for
placing unbound runtime science code: a changed scientific implementation still
requires its own frozen successor and provenance.

