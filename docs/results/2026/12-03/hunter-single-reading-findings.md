# One-reading sensitivity in the Hunter vacuum data

The joint shape discrepancy can be reconciled by changing one
frequency observation at either 0° or 20° pitch. There are
**five** alternative compatible readings at 0° and **three**
at 20°. The same model already admits every reading at 40°.
Every candidate below has an attaining solution at the printed
speeds. The remaining eight omissions at 0° and 20° are
excluded even when speeds can move independently by ±0.5 rpm.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548) ·
[Full-series speed-window comparison](hunter-joint-speed-window-findings.md)

| Pitch | Mode | Printed speed | Needed change beyond the ±5 mHz display interval at printed speeds |
|---:|---:|---:|---:|
| 0° | 1 | 1,567 rpm | −869.894 mHz |
| 0° | 1 | 2,609 rpm | +340.386 mHz |
| 0° | 2 | 1,589 rpm | −319.354 mHz |
| 0° | 2 | 2,614 rpm | +145.767 mHz |
| 0° | 2 | 3,585 rpm | −281.051 mHz |
| 20° | 1 | 4,513 rpm | −429.790 mHz |
| 20° | 1 | 6,016 rpm | +148.873 mHz |
| 20° | 1 | 6,983 rpm | −233.791 mHz |

Each magnitude is the exact fixed-speed minimum rounded for
display. It measures the extra change beyond the nearest
edge of the display interval. Over the independent speed
windows these fixed-speed numbers are attainable upper bounds.
The speed knot of the candidate row remains in both modes of
each constructive fit. The other frequency windows and the
order and curvature constraints continue to apply.
[Exact witnesses and duals](../../../../successors/hunter-single-reading-v1.0.1/results/study.json)

The first capture failed because its JSON writer rejected
rational values. Its frozen inputs and empty result are
preserved. Version 1.0.1 repeats the same calculation with
exact rational serialization. The independent audit checks all
23 measurement omissions, six new speed-window exclusions,
two inherited first-mode exclusions and eight correction optima.
The isolated replay reproduces the corrected result byte for byte.
[Serialization deviation](../../../../successors/hunter-single-reading-v1.0.1/deviation.json) ·
[Verification](hunter-single-reading-verification.json)

The five and three compatible alternatives leave measurement
attribution and model error unresolved. The result remains
conditional on the original labels identifying the two lowest
modes of the symmetric model at each pitch.
