# Pitch and the measured bending frequencies of a rotating propeller

The WADC S‑5 scale blade was tested in an evacuated chamber. Hunter
reports 23 measured frequencies for the first two bending modes at
three pitches. We transcribed the section properties and measured
rows from the NASA technical note and ran a clamped, two-direction
beam model using those properties directly. None of the frequencies
were used as fit targets. The two stationary values in the source
table are published calculations and enter only as numerical
comparators.
[NASA TN D‑6064](https://ntrs.nasa.gov/citations/19710003548) ·
[Method and transcription](../../../../successors/hunter-twisted-blade-v1/README.md)

## What the archive distinguishes

Centrifugal tension increases the bending stiffness in both
transverse directions. The in-plane displacement also changes
centrifugal acceleration, producing a negative tangential stiffness
term proportional to spin speed squared. The pitch changes how the
weak bending direction projects onto this term. The comparison
keeps the same geometry, spanwise mass, elastic properties and
tension in both calculations.

| Published mode | Measured rows | Mean absolute relative error with the rotating-frame term | Mean absolute relative error with tension alone | Hunter's published calculation |
|---|---:|---:|---:|---:|
| 1 | 14 | 2.69% | 18.93% | 2.11% |
| 2 | 9 | 1.84% | 3.48% | 1.24% |

With the rotating-frame term, all 23 errors are below 5% and the
largest is 4.72%. At 40° pitch the first-mode mean error falls
from 33.45% to 2.91%. The rotating-frame calculation places every
first-mode reading on its observed side of the shaft frequency.
The tension-only model misses the two negative offsets at that
pitch. These comparisons concern discrete frequency measurements.
Excitation, damping and stress amplitudes would require further
evidence.

## An exact test with freely fitted curves

Without the tangential term, a uniform change in pitch rotates the
mass and stiffness eigenproblem without changing its frequencies.
Moreover, the tension form is positive semidefinite, so each ordered
frequency is nondecreasing with speed. The follow-up grants the
model any nondecreasing speed-frequency curve common to all pitches.
For the first mode even this larger class needs at least **12.5733%**
maximum relative error, or **12.285 Hz** under absolute error.
The relative bound follows from the observed drop from 93.07 Hz
at 4,486 rpm and 0° to 72.28 Hz at 4,503 rpm and 40°. A monotone
frequency witness attains the exact bound at the printed speeds.

Giving every printed frequency a 5 mHz display-rounding halfwidth
changes the relative bound to 12.5673% and the absolute bound to
12.280 Hz. The second-mode order-only relative floor is 0.0744%
at the printed values, so the two branches provide different
evidence for pitch dependence. The rounding assumption represents
the printed precision. Instrument uncertainty, repeat specimens,
support compliance and applicability to other blades remain open.
[Exact order study](../../../../successors/hunter-pitch-order-v1/README.md) ·
[Order verification](hunter-pitch-order-verification.json)

## Verification

The 18- to 36-element mesh change was at most 0.026230 Hz. A
global Ritz basis agreed with the 36-element model to within
0.005296 Hz across 50 model-row comparisons. Converting Hunter's
separately rounded customary-unit table changes the results by
at most 0.009210 Hz. The numerical checks also include a
stationary analytic cantilever and 12 pitch-invariance controls.
The exact order audit verified 8 certificates and 92 frequency
checks. Both results replayed byte for byte from staged sources
on Python 3.11 and were audited on Python 3.12. The staged
processes rejected altered freeze or outcome hashes.
[Spectrum verification](hunter-twisted-blade-verification.json)

```sh
python3.12 -B tools/verify_hunter_twisted_export.py \
  --freeze-sha256 1dc54838d2deae486a8e5f6e560c55129fc901612a4cfdd997ee4ce607cf8f7d \
  --study-sha256 0483a8fd9b0e5424f0ae56d9f3afb54cf6c0851af84bd879dfa0bb4e50c7189c \
  --replay-python python3.11 --audit-python python3.12
python3.12 -B tools/verify_hunter_pitch_order_export.py \
  --freeze-sha256 d0e44fbcf0416855f206bc7910a2413019e2cbc9dc2507842912277e5b3c6c32 \
  --study-sha256 bf3eb458dd3ebe25fea664eba8b90481f2174b193ec5d80838e9b48d813af29b \
  --replay-python python3.11 --audit-python python3.12
```
