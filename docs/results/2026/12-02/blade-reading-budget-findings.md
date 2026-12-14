# First-flap reading precision under unmatched shaft speeds

At the five inherited rotating settings, a speed difference of
up to **1 rpm** still admits full first-flap reversal with
**±1.4 mHz** of independent additive error per reading. The common
critical halfwidth across those five settings lies between
**1.4074 and 1.4369 mHz**. At a 10 rpm difference, every rotating
setting loses the strict reversal guarantee even at zero
additive error. The inherited setting at rest still allows
**9.7369–9.7490 mHz** at 10 rpm.
[Frozen endpoint and box certificates](../../../../successors/blade-reading-budget-v1/results/study.json)

The study keeps each inherited batch bending scale, root and
bending scatter allowance, gain correlation and nominal
speed. The bands are one-sided because the nominal speeds
are the endpoints of the 0–3,000 rpm model domain. Their
width equals the largest possible difference between realized
speeds. The ±50 ppm gain assumption and common offset treatment
are inherited. Each attaining bound uses one fixed triple
throughout its speed band.
[Inherited settings](blade-speed-mismatch-findings.md) ·
[Method](../../../../successors/blade-reading-budget-v1/README.md)

| Root stiffness (N·m/rad) | Bending scatter (±ppm) | Gain model | Nominal speed (rpm) | Critical error halfwidth at 1 rpm (mHz) |
|---:|---:|---|---:|---:|
| 1,792 | 0 | Shared | 3,000 | 1.5745–1.6078 |
| 1,792 | 0 | Independent | 0 | 10.1646–10.1675 |
| 7,168 | 0 | Shared | 3,000 | 1.4681–1.4687 |
| 7,168 | 0 | Independent | 3,000 | 1.4074–1.4369 |
| 7,168 | 1,000 | Shared | 3,000 | 1.4191–2.8562 |
| 7,168 | 1,000 | Independent | 3,000 | 1.4419–3.3165 |

Brackets are rounded outward. Strict ordering requires error
below the critical halfwidth. At 0.1 rpm, the common critical
halfwidth for the five rotating settings is **9.1414–9.1716 mHz**.
All six matched-speed witnesses still admit ±10 mHz.
Eighteen of the 24 brackets meet the registered width target
of 0.05 mHz. The remaining six use the full middle-box split
budget and retain their wider enclosures. The common rotating
limit at 1 rpm is controlled by the 7,168 N·m/rad setting with
zero bending scatter and independent gain.

The independent audit rebuilt 546 modal enclosures and checked
225 boxes covering the admitted middle blade parameters. The
Gitless replay reproduced all 24 brackets byte for byte. The
28 base tests, two successor tests, original and current native
replay, diagnostics and the 45-envelope FND-01 validation passed.
[Verification](blade-reading-budget-verification.json)

The result concerns the authored continuous beam and the fixed
elastic cases inherited from the calibration study. Actual
shaft matching, instrument repeatability and loaded-joint
calibration remain unmeasured.

## Reproduce the verification

```sh
python3.12 -B tools/verify_blade_reading_export.py \
  --freeze-sha256 4011b61badee0d7c88a71a9d97e976369145ee06e01a535deca56e8e4ce7e9ae \
  --study-sha256 8940e18b88374cd894a4c62f1625b324a967f3f81f652f4ff4156136150fb437 \
  --replay-python python3.11 --audit-python python3.12
```
