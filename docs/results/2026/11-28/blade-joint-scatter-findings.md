# Joint stiffness scatter and first-flap order

The three modeled blade profiles preserve their first-flap frequency order
under progressively larger independent joint-stiffness deviations as
nominal root stiffness rises across the five tested values. With ±0.2%
bending-rigidity variation, the certified joint allowance rises from
±1 ppm for 28 N·m/rad to ±10,854 ppm (±1.0854%) for 7,168 N·m/rad.
Strict reversals are exhibited at ±2 and ±10,858 ppm, respectively.
[Targeted 28 N·m/rad certificate](blade-joint-28-findings.md)

Each cell shows **certified allowance / witnessed reversal** in ppm of
nominal joint stiffness. The first number guarantees strict order across
both adjacent profile pairs, 0–3,000 rpm, a common bending-rigidity factor
from 0.9 to 1.1 and independent pointwise deviations within the column's
allowance. The second number gives an admissible parameter combination
that reverses one pair. The intervening values are outside those proofs.

| Nominal root stiffness (N·m/rad) | 0% bending scatter | ±0.1% bending scatter | ±0.2% bending scatter |
| ---: | ---: | ---: | ---: |
| 28 | 106 / 110 | 52 / 56 | 1 / 2 |
| 112 | 459 / 463 | 243 / 247 | 27 / 31 |
| 448 | 2,081 / 2,085 | 1,203 / 1,207 | 324 / 328 |
| 1,792 | 5,755 / 7,351 | 5,755 / 5,819 | 2,238 / 2,242 |
| 7,168 | 23,289 / 31,481 | 17,091 / 21,187 | 10,854 / 10,858 |

The 28 N·m/rad entry at ±0.2% uses the separate one-ppm proof. The
unmodified sweep certifies 0 ppm in that cell and witnesses reversal at
2 ppm. For 1,792 N·m/rad with zero bending scatter, the captured continuous
cover gives 5,303 ppm. The 5,755 ppm certificate at the same stiffness
and ±0.1% bending scatter also applies to zero scatter by set inclusion.
The ±0.1% search hit its depth limit four times before it certified
5,755 ppm. Those attempts remain in the result.
The independent mathematical audit reintegrated all 15 reversal
witnesses and verified the 2,292 rectangles in the continuous covers.
[Captured matrix and search traces](../../../../successors/blade-joint-scatter-v1/results/study.json) ·
[Verification receipt](blade-joint-scatter-verification.json)

## Reversals during rotation

Three first-capture reversal witnesses involve the outboard-force profile
and the uniform profile at positive speed. The other twelve witnesses use
the uniform and complement profiles at 0 rpm.

| Nominal root stiffness (N·m/rad) | Bending scatter | Joint scatter | Speed | Common rigidity factor |
| ---: | ---: | ---: | ---: | ---: |
| 1,792 | 0% | ±7,351 ppm | 2,812.5 rpm | 1.10 |
| 7,168 | 0% | ±31,481 ppm | 2,000 rpm | 1.05 |
| 7,168 | ±0.1% | ±21,187 ppm | 2,437.5 rpm | 1.10 |

At each of these three material and joint allowances, both adjacent pairs
retain strict order at 0 rpm for every common rigidity factor from 0.9
to 1.1. The matched control therefore establishes a change of ordering
with speed at the captured reversal parameters. Its local-coordinate
audit reintegrated the three rotating witnesses and all eight intervals
of the stationary covers.
[Control protocol and reproduction](../../../../successors/blade-joint-scatter-v1.0.1/stationary-control/README.md) ·
[Stationary certificates](../../../../successors/blade-joint-scatter-v1.0.1/stationary-control/result.json) ·
[Independent integration](../../../../successors/blade-joint-scatter-v1.0.1/stationary-control/audit.json)

## Applicability

The stiffnesses and scattering bands are inputs to the linear rotating
beam model. The matched mass profiles, centrifugal tension, and spring
boundary condition are held fixed. Measurements of root compliance and
material scatter, amplitude dependence, damping, and rotating modal
frequencies would be needed to apply these bounds to a manufactured blade.
[Published compliance and modal measurements](blade-joint-measurement-sources.md)

The first capture uses the frozen 1.0.0 protocol. The independently
versioned 1.0.1 evaluator retains the same search and writes individual
spring artifacts. All 15 result records agree exactly across the two
methods. [Protocol](../../../../successors/blade-joint-scatter-v1/README.md) ·
[Direct evaluator and arithmetic controls](blade-joint-direct-method.md)
