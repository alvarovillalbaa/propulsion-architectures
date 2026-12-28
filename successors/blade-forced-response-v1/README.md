# Authored harmonic flap response v1

One question: how do hypothetical damping and forcing change steady response
near the exposed2P/3P roots, and when does the formal solution exceed the
inherited linear-regime criteria? Read [protocol](protocol.json) and
[derivation](reference.md). This is a successor to the preserved
[critical-speed study](../blade-critical-speeds-v1/README.md), not a rewrite.

The matrix contains60 unit-force conditions,180 FE solves and180 independent
polynomial solves. The50N alternative derives from the1N response; it adds no
independent solve. Formal large responses and indeterminate field bounds remain
visible. Neither force amplitudes nor viscous damping are measured.

Use an existing compatible Python3.12/3.11 runtime without installing anything:

```sh
python -B -m unittest discover -s successors/blade-forced-response-v1/tests/unit
python -B successors/blade-forced-response-v1/study.py seal
python -B successors/blade-forced-response-v1/study.py capture --freeze-sha256 FREEZE
python -B successors/blade-forced-response-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-forced-response-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-forced-response-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Seal/capture/audit are first-attempt operations, not refresh commands. Replays
read existing bytes and reject source/output drift. First results, negative
findings and source contracts must be retained. A scientific correction after
sealing needs a new version and deviation. Source proof is not fresh-install,
empirical damping/load identification, fatigue or assembled-rotor qualification.
