# Simultaneous first-flap order in three rotating blade cases

The outboard-force profile has a lower first-flap frequency than the
complementary profile throughout 0–3,000 rpm and common bending scales
0.9–1.1 at each of the three inherited joint-scatter allowances. The
64 exact rectangles cover the full domain for all three cases. This
outer order holds for all independent blade-wise material and spring
settings within those allowances, including pointwise variations in
bending rigidity.

At 3,000 rpm and each inherited common scale, exactly three strict orders
are attainable. With A denoting the outboard-force profile, B the
uniform profile, and C the complementary profile, they are
`A < B < C`, `B < A < C`, and `A < C < B`. The nominal setting witnesses the
first order. The other two follow from their respective adverse corners
and the universal outer order. Each witness uses one setting per blade.
The three remaining strict orders would require `C < A`.

## Joint scatter for full reversal at 3,000 rpm

| Nominal spring (N·m/rad) | Independent bending allowance (± ppm) | Common scale | Inherited joint allowance (± ppm) | Full reversal excluded through (± ppm) | Full reversal attainable at (± ppm) | Outer-order rectangles |
|---:|---:|---:|---:|---:|---:|---:|
| 1,792 | 0 | 1.10 | 7,351 | 14,366 | 14,367 | 24 |
| 7,168 | 0 | 1.05 | 31,481 | 51,612 | 51,840 | 20 |
| 7,168 | 1,000 | 1.10 | 21,187 | 44,718 | 44,719 | 20 |

The joint allowance is a symmetric relative half-width around the
nominal spring. The maximum outboard and minimum complementary
eigenvalues certify the excluded endpoints. At each attainable
endpoint, the maximum outboard exceeds the minimum complementary.
The two strict adjacent inversions from the inherited allowance are
still individually attainable because the admissible sets expand.
Together the three inequalities ensure a uniform-blade eigenvalue
strictly between the outer eigenvalues, with one parameter choice
for each blade. See the [interval argument and registered method](../../../../successors/blade-three-way-order-v1/README.md).

The 51,726 ppm intermediate comparison in the 7,168 N·m/rad case
with zero independent bending variation is unsigned. The frozen
search retains its 228 ppm bracket. The other brackets are 1 ppm
wide. These point brackets apply to the speed and common scales in
the table. The continuous result applies to the inherited joint
allowances in the fourth column.

## Evidence

The frozen study records rational gaps, trial coefficients, the
complete tiling and all point probes. The separate audit integrates
the modal polynomials in local coordinates and checks the tiling,
signs and bracketing sequence. The isolated Gitless export replays
the original capture byte for byte and rejects wrong study and
protocol pins.

- [Protocol](../../../../successors/blade-three-way-order-v1/protocol.json) and [first capture](../../../../successors/blade-three-way-order-v1/results/study.json)
- [Independent audit and source export verification](blade-three-way-order-verification.json)
- [Inherited individual crossings](../11-28/blade-order-crossings-findings.md) and [physical measurement source intake](../11-28/blade-joint-measurement-sources.md)

The beam, mass profiles, and linear root springs are modeled inputs.
Physical application requires independent material scatter, attachment
compliance under load, and rotating modal measurements.
