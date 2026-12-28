# The second Hunter mode adds a curvature constraint at zero pitch

At **0° pitch**, the first Hunter mode alone admits a concave
curve. Jointly fitting the first mode and the sum of the first
two squared frequencies requires **0.044940% minimum relative
frequency discrepancy** with ±0.005 Hz display allowance. The
analysis keeps each recorded speed exactly as printed. At 20°
the first branch still sets the bound and at 40° both modes
admit a joint shape witness at the printed readings.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548) ·
[Joint shape method](../../../../successors/hunter-joint-mode-curvature-v1/README.md)

| Pitch | Display allowance | First-mode discrepancy | Joint two-mode discrepancy |
|---|---:|---:|---:|
| 0° | 0 Hz | 0 | 0.049264% |
| 0° | ±0.005 Hz | 0 | 0.044940% |
| 20° | 0 Hz | 0.074383% | 0.074383% |
| 20° | ±0.005 Hz | 0.069737% | 0.069737% |
| 40° | 0 Hz | 0 | 0 |
| 40° | ±0.005 Hz | 0 | 0 |

Values are worst relative frequency discrepancies rounded for
display. The two modes were recorded at different speeds, including
2,609 rpm for mode 1 and 2,614 rpm for mode 2 near the limiting
part of the zero-pitch series. The joint fit uses 23 measured rows
at their native speeds. At each speed without a reading for one
mode, the fit leaves that ordinate free within the joint constraints.
It therefore needs neither matched measurements nor a resampled
second-mode curve.
[Exact squared-frequency witnesses and certificate multipliers](../../../../successors/hunter-joint-mode-curvature-v1/results/study.json)

The audit verified six exact optima, 68 concavity checks and 46
reading checks. It independently reconstructed the supporting
inequalities from the original speed and frequency records.
Python 3.11 reproduced the captured result byte for byte and
Python 3.12 verified the audit in a read-only, network-denied
Gitless stage. The 28 native tests, frozen replays, analysis
checks and sizing ledgers also passed.
[Verification](hunter-joint-mode-curvature-verification.json)

The test assumes the two annotated branches are the two lowest
modes of a symmetric fixed-mass stiffness model affine in squared
speed. The shape witness establishes compatibility with the
inequalities. Identifying the physical mode shapes, a specific
support model and the sensitivity to speed calibration needs
further evidence.

## Reproduce the verification

```sh
python3.12 -B tools/verify_hunter_joint_curvature_export.py \
  --freeze-sha256 bee7ed8b6b7f329a97a8191d47f83704ed17b375651eb77da7efd0a5e985466e \
  --study-sha256 a8f29d4df447a2d4f46f86aad3df2baf6b7443f6044e34bf9604998a94df12ad \
  --replay-python python3.11 --audit-python python3.12
```
