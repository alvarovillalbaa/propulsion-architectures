# Common zero offsets leave a shared-pitch obstruction

With independent ±0.5 rpm and ±0.005 Hz display allowances, separate
concave first-mode curves at the three Hunter pitches require a common
frequency increase of **9.018821 Hz** if speed is left at its reported
zero. If only the tachometer zero is adjusted, the least common
correction is **−378.467392 rpm**. The full shared-pitch shape is excluded
for every pair of common corrections in **±100 rpm and ±15 Hz**, even
though separate concave curves are feasible within that box.
[Exact results](../../../../successors/hunter-common-zero-v1/results/study.json) ·
[Hunter's Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62)

## The independent-pitch frontier

The table gives the smallest common frequency increase for each
absolute common speed allowance. The minimizing correction uses the
negative end of the speed allowance until the frequency correction
reaches zero. The same two offsets apply to all 14 measured first-mode
readings. Only the individual display errors may vary by reading.

| Common speed allowance (rpm) | Required frequency increase at printed speeds (Hz) | Required frequency increase with independent ±0.5 rpm (Hz) |
|---:|---:|---:|
| 0 | 10.170242 | 9.018821 |
| 25 | 9.553232 | 8.414163 |
| 50 | 8.937593 | 7.810783 |
| 100 | 7.710409 | 6.607841 |
| 250 | 4.061288 | 3.029273 |
| 500 | 0 | 0 |

At printed speeds the speed-only correction is **−419.305862 rpm**.
The 20° readings at 4,513, 6,016 and 6,983 rpm determine both frontiers.
The calculation checks every chord of each pitch over the continuous
frontier, so each point of the boundary has a single compatible curve
per pitch. A positive common gain on either corrected axis preserves
the concavity inequalities. [Method](../../../../successors/hunter-common-zero-v1/README.md)

## Why the shared fit still fails

The 20° chord supplies a lower frequency correction for each interval
of possible tachometer offsets. For every remaining correction, the
first readings at 0° and 40° then force a difference in normalized
squared frequency larger than the shared angular-projection bound.
The excess over the upper bound on sin(40°) is at least
**0.01823796** with the independent half-rpm allowance. The excess is
dimensionless, using squared frequencies divided by squared rotation
frequency. The result applies throughout the registered correction box.
[Inherited shared-pitch conditions](hunter-shared-pitch-findings.md)

The independent audit verified 48 continuum chord inequalities,
168 attaining reading placements and all 400 angular test intervals.
The archived results replayed byte for byte in a network-denied
Gitless stage. Actual instrument calibration, mounting effects and
the physical cause of the 20° discrepancy remain unverified.
[Verification](hunter-common-zero-verification.json)
