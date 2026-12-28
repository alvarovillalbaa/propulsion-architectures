# Cubic pressure conditioning v1

Last updated: 2026-11-17

This AE-03 consumer closes complete same-temperature pure-stream pressure
conditioning for the [EN-02 PR chemical reference](../../../storage-density/successors/cubic-gas-thermodynamics-v1/README.md).
It retains36 rows:18 existing producer conditions crossed with reversible and
authored0.8 directional work efficiencies. Read the [boundary derivation](reference.md),
[protocol](protocol.json) and [raw source contract](source-contract.json).

`conditioning.evaluate(source_case,reference_case,profile)` is a mathematical
endpoint helper. The study driver admits only the exact pinned source handoff.
An independent volume/pressure path audit recomputes work, caloric changes,
reference chemistry and complete first/second laws. No EN-02 Python imports,
runtime network, dependency installation or new environment is required.

Run from this directory with an already available Python3.11+ runtime:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Inspect each raw digest before the next action. Capture/audit claims are exclusive
and survive failure or interruption; never remove one to retry. Retain all36
attempts and first outputs. Postfreeze correction requires a successor and
deviation preserving the original. FND checking, if separately performed,
validates envelope and raw integrity only.

All old source matrices and outcomes remain immutable. PR accuracy and the
efficiencies are unvalidated model assumptions. This is no installed-storage,
fuel-cell, hardware, aircraft or safety qualification. Reversible pressure-work
cancellation is a state-function identity; replay on exposed conditions is not
an independent physical confirmation.
