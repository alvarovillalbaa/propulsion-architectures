# Working in propulsion-architectures

Last updated: 2026-11-04

Implement AE-03 only. Read README.md, docs/provenance/AE-03-propulsion-architectures.md,
docs/references/model.md and the selected experiments/*protocol.json first.
Keep runtime offline and standard-library only. Preserve frozen protocols,
code bindings and outcomes. Corrections after freezing require a new version.
Component cards are T2 synthetic sensitivity inputs, never measured equipment.
Do not infer aircraft feasibility, fuel approval or certification from accounting.

Required checks: `PYTHONPATH=src python3.12 -m unittest discover -s tests/unit`,
`PYTHONPATH=src python3.12 scripts/verify.py`, replay and analysis checks documented
in README.md, and `git diff --check`. The spec explicitly requires numerical
fixtures and held-out checks. No dependencies, environments or large builds
while Storage Guard fails. No hardware, flight operation or provider calls.

For frozen commands, follow the [replay guide](docs/runbooks/frozen-replay.md).
Preserve the [source-layout-v2 freeze](successors/source-layout-v2/freeze.json) and prior evidence.
