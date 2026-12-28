# Correlated interiors of finite modal readout boxes

The [protocol](protocol.json), [inputs](inputs.json) and [derivation](reference.md)
extend the frozen [modal image study](../modal-consistency-v1/README.md).
All 70 source boxes and 560 corner decisions are retained. The new criterion
preserves the common compliance factor in both modal signatures and checks
one possible critical frequency ratio in addition to admitted corners.

An authored one-dimensional box has physical endpoints and an incompatible
interior point. It demonstrates why corners alone cannot be accepted universally.
It is separate from the 70 exposed source boxes and supplies no physical data.

The unchanged parent independent auditor is explicitly reused by both new paths
for legacy premises. The new critical roots and interior arithmetic have a
separate Decimal180 audit; legacy reuse is not newly independent verification.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Every source box includes its physical source center. Universal readout
consistency is not a parameter confidence set, material calibration or physical
error-coverage statement. Earlier outcomes remain unchanged; first outputs are
exclusive and frozen science changes require a successor.
