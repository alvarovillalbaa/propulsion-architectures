# Shared and independent gain errors in the first-flap comparison

With ±0.01 Hz independent additive error per reading, adding a shared
±50 ppm measurement gain preserves the earlier threshold intervals
for all three modeled cases. Allowing the ±50 ppm gain to vary
between readings raises the required root-stiffness scatter. The
increase is at least **2,564 ppm**, **7,639 ppm** and **7,876 ppm**,
respectively. Both arms admit an arbitrary common additive offset.
[Frozen method](../../../../successors/blade-clock-calibration-v1/README.md) ·
[Additive-only comparison](blade-resolved-reversal-findings.md)

| Root stiffness (N·m/rad) | Independent bending allowance (± ppm) | Shared gain threshold (± ppm) | Independent gain threshold (± ppm) | Added scatter from independent gain (ppm) |
|---:|---:|---:|---:|---:|
| 1,792 | 0 | 25,805–26,001 | 28,565–28,889 | 2,564–3,084 |
| 7,168 | 0 | 76,498–76,694 | 84,333–84,570 | 7,639–8,072 |
| 7,168 | 1,000 | 71,042–71,238 | 79,114–79,351 | 7,876–8,309 |

The threshold is the smallest symmetric relative root-stiffness
half-width that permits a full reversal robust to the stated
measurement errors. The exclusion covers every common speed
from 0 to 3,000 rpm and bending scale from 0.9 to 1.1. All six
intervals meet the 384 ppm bracket target. Every upper witness
uses common bending scale 1.10. The shared-gain witnesses are
at 3,000 rpm. The independent-gain witness for the 1,792 N·m/rad
root is at rest, and the two stiffer-root witnesses are at 3,000 rpm.
[Exact intervals, rectangles and attaining comparisons](../../../../successors/blade-clock-calibration-v1/results/study.json)

The common additive offset cancels. A common gain multiplies each
frequency gap by one positive factor. An independent gain can
shrink a gap by acting in opposite directions on the two frequencies.
The continuous middle-mode range must meet both adjacent comparison
limits. The certificates verify that simultaneous condition at the
upper endpoints.

The independent audit verified 449 exclusion rectangles and 18
attaining gap inequalities. A read-only Gitless tree reproduced
the capture byte for byte. The 28 native unit tests, pilot and main
replay, diagnostics, 45 FND-01 envelopes and native isolated replay
also passed.
[Verification](blade-clock-calibration-verification.json)

Gain error, additive repeatability and independent variation in loaded
root stiffness are authored sensitivity inputs. Measurements of those
quantities and transfer to real rotating attachments remain open.

## Reproduce the verification

```sh
python3.12 -B tools/verify_blade_calibration_export.py \
  --freeze-sha256 24073bbc2b4c992baf5e3e70ba43b060aa214a7952930933ef500db32ae135a1 \
  --study-sha256 019ff623a45036350ec0dafbc65bab769e29dd7872c200669fe776317a2638ca \
  --replay-python python3.11 --audit-python python3.12
```
