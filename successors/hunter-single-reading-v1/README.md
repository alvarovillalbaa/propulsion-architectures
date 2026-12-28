# One-reading sensitivity of the Hunter joint-mode discrepancy

The [Hunter speed-window study](../hunter-joint-speed-window-v1/README.md)
retains a discrepancy at zero and twenty degrees. This successor
suppresses one reported frequency interval at a time and leaves that
reading's speed knot in the constructive fit. It retains all 23
original measurements and both calculated-only stationary controls.

An omission is sufficient if there is an exact fit for every remaining
reading. A relaxation without the omitted knot can prove insufficiency
throughout the independent speed windows. At 20° the existing first-mode
exclusion is enough when the omitted record is from the second mode.

For each sufficient omission, a second exact program moves the
omitted squared frequency as close to its display interval as possible
at the attaining speed placement. The resulting correction amounts are
upper bounds on the smallest change when all speeds may move. Conflicting
readings may come from measurement variation or from the model being
insufficient. The calculation uses neither an outlier probability nor
independently measured mode shapes.

```sh
python3.12 -B successors/hunter-single-reading-v1/run_single.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hunter-single-reading-v1/run_single.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
