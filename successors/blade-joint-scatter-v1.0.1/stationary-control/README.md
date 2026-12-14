# Matched stationary controls for rotating reversals

Select every row in the pinned 1.0.0 capture whose reversal occurs at
positive speed. Use each captured material and joint allowance. Under
the same adverse material and joint corners, test both adjacent first-flap
orders at zero speed throughout the shared rigidity interval.

The stationary control uses the inherited vertex bound in one dimension,
at 0 rpm. It tries the original stationary trial, then a midpoint refit,
then bisects the common rigidity interval. Preserve every interval that
reaches the inherited depth limit with no certificate. A separate local
coordinate integration checks the stationary and rotating signs and the
full one-dimensional cover. This control is selected from the first
capture and uses the same authored blade model.

With Python 3.12, run `python3.12 -B control.py seal` once. Use its output
with `capture --freeze-sha256 PIN` and `audit --freeze-sha256 PIN
--result-sha256 HASH`. Use the emitted result hash for the audit.
