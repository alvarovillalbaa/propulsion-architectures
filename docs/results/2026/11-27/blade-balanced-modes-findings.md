# First flap frequency at fixed blade mass, centroid and polar inertia

The three registered profiles give distinct first flap frequencies in
the continuous clamped-free Euler–Bernoulli model. The complementary
redistributions differ by **0.122926–0.127880 Hz** at zero spin.

| Added-mass profile | 24-cell enclosure (Hz) | 48-cell enclosure (Hz) |
| --- | ---: | ---: |
| Outboard force witness | 22.182312–22.192098 | 22.184112–22.186568 |
| Uniform | 22.245205–22.255074 | 22.246984–22.249462 |
| Complement | 22.307740–22.317693 | 22.309494–22.311992 |

All three profiles have a total mass of 0.34992 kg, a centroid 0.275 m
from the rotation axis and a polar inertia of 0.0323676 kg·m², using the
parent one-dimensional radial mass convention. The flap rigidity is
50.4 N·m². The selected profile is the archival level that raised
the centrifugal-force coefficient at three quarters span by 8.394%.
Its frequency is below the uniform frequency. Modal mass weights the
line density by squared displacement, which varies along the span.
The integrated mass moments therefore leave room for different modal
mass and steady centrifugal stiffening.
[Parent load bounds](blade-balanced-mass-findings.md)

The same ordering is certified for every shared constant spin from
0 to 73 rpm in the beam model. The two sufficient open upper endpoints
are enclosed by 73.847098–73.847099 rpm and 73.666783–73.666784 rpm.
These values bound the interval established by the trace inequality.
The frequency order above that interval, including at the original
1,500 rpm fixture speed, remains unresolved by this calculation.

The rational certificates bound the omitted curvature space as well
as the finite compression. Refining from 24 to 48 cells narrows
all three intervals. Independent exact quadrature reconstructs the
Ritz lower values, row upper bounds and omitted traces. Both uniform
enclosures contain the separately bracketed analytic frequency.
[Derivation](../../../../successors/blade-balanced-modes-v1/README.md) ·
[MIT uniform cantilever solution](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/9aebe9fc6669d928aa716a5033cc9c9f_lab_1_s04.pdf)

The claim covers three specified mass profiles with the same authored
stock, geometry and stiffness. Extremal profiles over the admissible
class, measured stock properties, attachment compliance, damping,
aerodynamic coupling and physical rotor tests remain open.
[Frozen result](../../../../successors/blade-balanced-modes-v1/results/study.json) ·
[Verification](blade-balanced-modes-verification.json)
