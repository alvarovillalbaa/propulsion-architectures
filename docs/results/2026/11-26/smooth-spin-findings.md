# Bending growth persists with finite spin ramps

With a fixed period, all four of the three-term parent growth cases
still grow at every tested ramp duration between 0.36 and 2.88 ms.
This includes the registered 1.44 ms primary case, where two dwell
pairs certify growth in all three Galerkin spaces. When both parent
plateaus are held and 1.44 ms ramps extend the period, all four
parent growth cases in the three-term model certify decay. The
previously unresolved pair certifies growth on that schedule.
[Jump-model comparison](periodic-spin-findings.md)

The table covers the nine dwell pairs in the three-term space at
1,500–3,000 rpm and normalized mass damping 1/4. Each duration is
for one ramp. Counts are given as growth, decay and unresolved.

| One ramp | Approximate duration | Fixed period | Fixed plateaus |
|---:|---:|:---:|:---:|
| 1/64 | 0.36 ms | 4 / 4 / 1 | 5 / 4 / 0 |
| 1/32 | 0.72 ms | 4 / 4 / 1 | 3 / 6 / 0 |
| 1/16 | 1.44 ms | 4 / 4 / 1 | 1 / 8 / 0 |
| 1/8 | 2.88 ms | 4 / 5 / 0 | 0 / 9 / 0 |

For the parent low/high dwells of 1/4 and 3/16, the 1.44 ms ramp
gives a real negative multiplier whose magnitude is between
1.5291290 and 1.5291329 at a period of about 10.10 ms. A state on that
multiplier's eigendirection grows by approximately 53% per cycle.
Holding the plateaus makes the period about 12.98 ms, with certified
decay. The schedule with a fixed period also retains the parent
cycle mean of squared speed. These results show why ramp duration
alone is insufficient to describe the stability of the schedule.

Across 216 ramped cases, 66 certify real growth, 147 decay and
three remain unresolved. The paired cohort reproduces all 27
zero-ramp characteristic polynomials. The independent reconstruction
checks every ramped case in the original monomial basis, using
two Decimal meshes and a different starting phase.

These are pointwise finite-dimensional certificates for the chosen
cubic ramps and prescribed stiffness. The open checks include
stability under timing uncertainty, convergence as the Galerkin
space is enlarged, and comparison with measured damping and
acceleration coupling in a rotor.

[Protocol](../../../../successors/smooth-spin-v1/protocol.json) ·
[Exact results](../../../../successors/smooth-spin-v1/results/study.json) ·
[Verification](smooth-spin-verification.json)
