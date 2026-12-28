# First-mode curvature in the Hunter vacuum tests

The minimum relative frequency discrepancy at 20° is about
**0.062487%** even when each printed reading is given
±0.005 Hz and ±0.5 rpm. The reported first-mode frequencies at
0° and 40° admit concave squared-frequency curves at the printed
speeds and frequencies. The study covers all 14 experimental
first-mode rows at the three pitches.
[Hunter, NASA TN D-6064, Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62) ·
[Protocol](../../../../successors/hunter-first-mode-curvature-v1/protocol.json)

| Allowed reading halfwidths | Minimum worst-point relative frequency discrepancy at 20° |
|---|---:|
| Printed values | 0.074383% |
| 0.005 Hz with printed speeds | 0.069737% |
| 0.005 Hz and 0.5 rpm | 0.062487% |

At 20°, the observed fundamental is 83.74 Hz at 4,513 rpm,
106.66 Hz at 6,016 rpm and 122.08 Hz at 6,983 rpm. Concavity
in squared speed puts the middle reading at least 0.158793 Hz
below the chord requirement if the outer readings are held
fixed at their printed values. The relative discrepancy in
the table allows changes to all three readings and is attained
by a single concave curve across the five measurements.

With ±0.005 Hz retained and zero additional frequency discrepancy,
the minimum independent speed allowance across the three pitch
series is approximately **±4.807047 rpm**. At 20°, both outer
speeds of the limiting triple move up by that amount and its
middle speed moves down. This is a threshold on independent
reading deviations. A common multiplicative tachometer calibration
rescales every squared speed equally and leaves all chord weights
unchanged.
[Exact results and witnesses](../../../../successors/hunter-first-mode-curvature-v1/results/study.json)

## What this says about recalibration

For fixed pitch, mass and boundary conditions, a symmetric stiffness
model affine in squared speed imposes concavity on the lowest
squared frequency through the Rayleigh minimum. Replacing fixed
elastic properties, mass distribution or a fixed root spring within
that model class preserves concavity. Matching the 20° series more
closely than the bound thus requires additional measurement allowance
or a model outside that class. The result is a tight bound for concave
curves and a lower bound for the narrower mechanical models. Hunter
reports that the experimental mode shapes were unavailable, and the
display sensitivities used here leave speed, frequency and pitch
measurement accuracy unverified. The discrepancy does not identify a
specific mechanical cause.
[Derivation and scope](../../../../successors/hunter-first-mode-curvature-v1/README.md) ·
[Hunter, experimental comparison](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=28)

The Gitless replay reproduced the result bytes under Python 3.11.
The Python 3.12 audit checked 12 certificates and 56 witness readings,
including the four limiting chords establishing positive bounds.
Wrong freeze and result hashes were rejected.
[Verification](hunter-first-mode-curvature-verification.json)

```sh
python3.12 -B tools/verify_hunter_curvature_export.py \
  --freeze-sha256 7af0f7c3e38fdfa7b2f1ca882bb4fcbb35fc422b9bccc50d09a14a621f74950f \
  --study-sha256 11c33f1aebc1f1fab72936f86767afba56d793b4144b450a4a4e9220b3cf4d36 \
  --replay-python python3.11 --audit-python python3.12
```
