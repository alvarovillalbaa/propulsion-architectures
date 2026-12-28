# Exact serialization correction for the Hunter reading study

The [first frozen implementation](../hunter-single-reading-v1/README.md)
computed the registered fits but its writer rejected rational values.
The [deviation](deviation.json) pins that attempt and the captured empty
file. This version calls the same computation and audit. It serializes
fractions as exact rational strings and leaves the measurement roster,
model, certificates and search limits in their original protocol.

```sh
python3.12 -B successors/hunter-single-reading-v1.0.1/replay_single.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hunter-single-reading-v1.0.1/replay_single.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
