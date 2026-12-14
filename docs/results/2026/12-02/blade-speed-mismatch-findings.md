# First-flap reversal needs closely matched speeds at the rotating witnesses

Independent speed mismatch rules out full first-flap reversal
by **0.013 rpm** in each of the five inherited settings at
3,000 rpm. The setting at rest admits a fixed set of three
blades through **6.264 rpm** and excludes every permitted set
at **6.269 rpm**. These bounds retain the earlier ±0.01 Hz
additive reading error and the corresponding ±50 ppm gain
correlation in each case.
[Frozen first capture](../../../../successors/blade-speed-mismatch-v1/results/study.json) ·
[Earlier gain comparison](blade-clock-calibration-findings.md)

The study holds the nominal speed, batch bending scale of 1.10,
and inherited root and bending allowances fixed. Each blade
can realize any speed in its own band. At the endpoint setpoints
the band is one-sided after clipping to 0–3,000 rpm. In these
cases the reported width is also the largest allowed difference
between realized speeds. One fixed middle blade has to meet
both adjacent frequency inequalities throughout the band.
[Method and proof conditions](../../../../successors/blade-speed-mismatch-v1/README.md)

| Nominal root, N·m/rad | Bending scatter, ± ppm | Gain error | Root scatter, ± ppm | Setpoint, rpm | Reversal verified through, rpm | Reversal excluded at, rpm |
|---:|---:|---|---:|---:|---:|---:|
| 1,792 | 0 | Shared | 26,001 | 3,000 | 0.012 | 0.013 |
| 1,792 | 0 | Independent | 28,889 | 0 | 6.264 | 6.269 |
| 7,168 | 0 | Shared | 76,694 | 3,000 | 0.006 | 0.007 |
| 7,168 | 0 | Independent | 84,570 | 3,000 | 0.000 | 0.001 |
| 7,168 | 1,000 | Shared | 71,238 | 3,000 | 0.001 | 0.003 |
| 7,168 | 1,000 | Independent | 79,351 | 3,000 | 0.004 | 0.009 |

The table gives the refined interval endpoints. Its zero lower
endpoint means the matched-speed witness is verified and the
positive transition lies below 0.001 rpm. All six first-capture
brackets meet the registered 0.050 rpm width. Three meet the
subsequent 0.001 rpm target. Nine unresolved queries remain
in the refinement at the middle-tile depth limit.
[Exact refined proof](blade-speed-mismatch-millirpm.json)

The lower endpoints each use one fixed middle stiffness and
rigidity. At the upper endpoints, an outer necessary frequency
inequality or a complete monotone cover excludes the middle
parameter choices. The independent audit reconstructs the
continuous beam integrals and both adjacent inequalities.
The first capture reproduced byte for byte from a read-only
Gitless tree. The finer result and audit matched across Python
3.11 and 3.12. The initial refinement entry failed to load an
ancestor audit module. The corrected import ordering and the
failed invocation are recorded in the verification receipt.
[Verification](blade-speed-mismatch-verification.json)

The result depends on the six inherited choices of speed,
rigidity and scatter. Changing those choices could change
the tolerances. Loaded-joint calibration, actual speed
repeatability and transfer to real fixtures need measurements.

## Reproduce the verification

```sh
freeze=3867f7bb81b424b28eacca619d5f57cf601916144825d7e3ba75619d6c4344bf
study=1d70d832c8da9a66f41168d2c7b68b2c644392e6bd69b44dd61d335154b645a1
python3.12 -B tools/verify_blade_speed_mismatch_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
python3.12 -B tools/check_blade_speed_mismatch_refinement.py --study-sha256 "$study"
```
