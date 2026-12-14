# Independent speed rounding leaves the Hunter discrepancy at zero pitch

At **0° pitch**, the joint first- and second-mode discrepancy
remains between **0.028356% and 0.033033%** with independent
allowances of **±0.5 rpm** and **±0.005 Hz**. The first figure
is a certified lower bound over all admitted speeds. The second
comes from one attainable fit. The earlier fixed-speed minimum
was 0.044940% with the same frequency allowance.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548) ·
[Fixed-speed calculation](hunter-joint-mode-curvature-findings.md)

| Pitch | Minimum discrepancy with printed speeds | Minimum discrepancy allowing independent ±0.5 rpm |
|---|---:|---:|
| 0° | 0.044940% | 0.028356–0.033033% |
| 20° | 0.069737% | 0.062487% |
| 40° | 0 | 0 |

The zero-pitch interval is rounded outward. The 20° value is an
exact threshold before rounding, set by the first mode. The
40° series has a feasible shape at the printed speeds and needs
zero additional discrepancy. Measured points enter at their
original, separate speeds. The analysis retains a latent
ordinate for the unmeasured mode at each native speed.

The certificate uses concavity of the first squared frequency
and of the sum of the first two squared frequencies. Their
chord coefficients are enclosed over the full squared-speed
boxes. The attaining zero-pitch witness moves seven speeds to
their allowed endpoints. The 2,609 and 2,614 rpm readings both
move down by 0.5 rpm, while the 3,583 and 3,585 rpm readings
both move up by 0.5 rpm in this numerical witness. Actual
tachometer errors remain unmeasured.
[Exact certificate and shifted readings](../../../../successors/hunter-joint-speed-window-v1/results/study.json) ·
[Method and assumptions](../../../../successors/hunter-joint-speed-window-v1/README.md)

The audit verifies the ordinate bounds from literal speed
corners, both relaxation certificates and all 23 measured
frequencies. Python 3.11 reproduced the captured result byte
for byte and Python 3.12 audited it in a read-only Gitless
stage with network access denied. Both rejected altered hashes.
[Verification](hunter-joint-speed-window-verification.json)

The result applies to the two lowest modes in the stipulated
symmetric stiffness model at fixed pitch. The measurement
windows represent display allowances. Measured mode shapes,
actual calibration and a physical explanation of the residual
remain open.

## Reproduce the verification

```sh
python3.12 -B tools/verify_hunter_speed_window_export.py \
  --freeze-sha256 d07c14a3d5065ae692cdb3bc5547e9c87aecdf3d8eae23df31213381fd3f4883 \
  --study-sha256 582864d8494ae148b7e0f8dda81cd66592ae1ab493bbcd7f96eb6e79c9456e74 \
  --replay-python python3.11 --audit-python python3.12
```
