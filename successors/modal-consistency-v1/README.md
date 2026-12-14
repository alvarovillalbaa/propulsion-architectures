# Nonlinear consistency of three stationary torsion readouts

The [protocol](protocol.json), [inputs](inputs.json) and [global image proof](reference.md)
extend the earlier [two-mode uniqueness argument](../two-mode-inference-v1/reference.md).
Uniqueness does not imply that a noisy readout has any physical solution.
The new theorem characterizes exactly which positive compliance/first-two-mode
readouts admit a positive-rigidity, positive-support, nonnegative-inertia triple
in the same stationary rod model.

All 35 exposed cases receive two new finite multiplicative readout boxes and
all 560 corners. These differ from the old differential-log boxes. Every box
contains the physical source center; an incompatible corner does not make its
whole inverse set empty. All-interior certificates use a conservative enclosing
rectangle and retain unresolved interiors explicitly. No full parameter error
set or metrology coverage is inferred.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

The primary reuses pinned directed arithmetic only. An independent Decimal160
audit verifies source modal and new massless-boundary endpoint certificates
without importing the primary image or interval code. First outputs are exclusive;
frozen science changes require a successor. No new observation, material fit,
rotating-blade qualification, physical validation or operating authority follows.
