# Periodic centrifugal stiffness can sustain bending growth

In the three-term Galerkin model at normalized damping **1/4**, alternating
the centrifugal stiffness associated with 1,500 and 3,000 rpm produces
a real growing multiplier in **four of nine** registered dwell pairs.
Four pairs certify decay and one remains unresolved. Two pairs show
growth in all three nested bases. All nine positive-damping fixed-speed
controls certify decay. [Straight-blade source model](../../../../successors/centrifugal-stiffening-v1/README.md)

| Low-speed dwell (normalized time) | High dwell 1/8 | High dwell 3/16 | High dwell 1/4 |
|---:|:---:|:---:|:---:|
| 1/4 | Unresolved | Growth | Decay |
| 5/16 | Growth | Growth | Decay |
| 3/8 | Growth | Decay | Decay |

For low and high dwells of 1/4 and 3/16, respectively, the three-term
model encloses the magnitude of a negative real multiplier between
1.544338 and 1.544343 after outward rounding. Along its eigenvector,
the displacement and velocity state reverses sign each period and
grows in magnitude. Normalized damping 1/4 corresponds to a modeled
mass-proportional rate near 10.834 per second for the source card.

The periodic coefficient changes the incremental centrifugal
potential while preserving displacement and velocity through each
jump. This is a source of energy in the reduced model even when
there is no prescribed transverse force. Over all 216 switching
roles, the interval test certifies 117 real-growth cases and 75
decays. It retains 24 unresolved cases. These results cover the
registered dwell pairs. They leave the intervening dwell intervals,
smooth speed changes and the continuum limit unverified.
[Structural energy background](https://ntrs.nasa.gov/citations/19740009497)

The bounds refer to a small-amplitude out-of-plane model with authored
geometry and damping. A connected rotor would require an acceleration
model, measured damping and coupling, and separate stress and fatigue
validation.

[Protocol](../../../../successors/periodic-spin-v1/protocol.json) ·
[Exact results](../../../../successors/periodic-spin-v1/results/study.json) ·
[Verification](periodic-spin-verification.json)
