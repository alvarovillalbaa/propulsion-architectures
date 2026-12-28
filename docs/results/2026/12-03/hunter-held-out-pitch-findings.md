# Held-out first-mode predictions at 20° Hunter pitch

The 0° and 40° series admit a common shape with their original
frequency display windows. Using only those frequencies to fit
the donor curves, each of the **five held-out 20° readings**
falls within its attainable one-reading interval. The intervals
at the two highest speeds are substantially wider.
[Frozen holdout method](../../../../successors/hunter-held-out-pitch-v1/README.md) ·
[Exact intervals](../../../../successors/hunter-held-out-pitch-v1/results/study.json)

| Printed speed (rpm) | Observed first mode (Hz) | Attainable interval at the printed speed (Hz, approximate) |
|---:|---:|---:|
| 1,568 | 37.66 | 37.064–37.704 |
| 2,585 | 53.44 | 52.545–53.978 |
| 4,513 | 83.74 | 82.537–84.733 |
| 6,016 | 106.66 | 100.397–109.994 |
| 6,983 | 122.08 | 81.165–126.520 |

These are individual projections under the stricter angular
bounds and printed donor speeds. The outer bounds account for
half-rpm donor windows at the same requested speeds. The
6,983 rpm request lies above both donors' observed speeds.

Revealing the whole 20° series gives a different result.
A single curve requires **15.890606 Hz²** of extra allowance
at printed speeds or **14.236523 Hz²** with independent
half-rpm speed allowances. Applying that extra allowance only
to the 20° series still attains the prior all-series minimum.
The predicted pointwise intervals admit different shapes
for different readings. When either 0° or 40° is withheld,
the remaining training set includes the incompatible 20°
series. The outer relaxation already requires more than
14.005 Hz² of additional donor allowance, so those nine
held-out readings remain unscored.
[Inherited lower bounds](hunter-shared-pitch-findings.md)

The audit verifies six training certificates, twenty projected
endpoints and both joint readbacks. The result tests the first
bending branch of one archived specimen under the inherited
shape family. Physical stiffness, mounting and instrument
calibration remain separate questions.
[Replay and audit](hunter-held-out-pitch-verification.json)

To reproduce the receipt from the repository root, run
`python3.12 -B tools/verify_hunter_holdout_export.py` with
`--replay-python` pointing to an existing Python 3.11 executable
and `--freeze-sha256` and `--study-sha256` set to the receipt pins.
