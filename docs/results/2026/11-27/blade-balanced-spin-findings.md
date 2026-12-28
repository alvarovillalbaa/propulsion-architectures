# First flap frequency under steady spin at fixed mass moments

The outboard-force witness has the lowest first flap frequency, the
uniform profile lies between, and the complementary distribution has
the highest. This order holds for **every shared constant speed from
0 to 3,000 rpm** in the continuous centrifugally prestressed beam.
All three line densities retain the same 0.34992 kg mass, 0.275 m
centroid radius and 0.0323676 kg·m² polar inertia under the parent
radial mass convention.
[Inherited profiles and stationary proof](blade-balanced-modes-findings.md)

| Steady spin (rpm) | Outboard-force witness (Hz) | Uniform (Hz) | Complement (Hz) | Complement minus witness (Hz) |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 22.184725–22.184726 | 22.247591–22.247592 | 22.310092–22.310093 | 0.125366–0.125368 |
| 1,500 | 36.535112–36.535113 | 36.582347–36.582348 | 36.629633–36.629634 | 0.094520–0.094522 |
| 3,000 | 61.467248–61.467249 | 61.509906–61.509907 | 61.552434–61.552435 | 0.085185–0.085187 |

At the fixture speed the complementary profiles differ by roughly
0.26% of the uniform frequency. The gap is smaller there than at zero
spin and smaller again at the 3,000 rpm control. These three points
establish the observed decreases between those speeds.

All 36 pair comparisons resolve on the twelve closed 250 rpm bands
without subdivision. The smallest certified lower bound on any ordered
squared-frequency gap is greater than 2.7795 Hz², for the complement
relative to the uniform profile over 250–500 rpm. The bound compares
both profiles at each common speed. It comes from an affine Ritz
difference and an exact upper bound on the faster profile's continuum
residual correction. The stationary trace and its first-mode lower bound
isolate the relevant rotating eigenvalue from the higher modes.
[Residual derivation](../../../../successors/blade-balanced-spin-v1/README.md) ·
[Temple–Kato residual estimates](https://arxiv.org/abs/math/0511408)

The result covers the first undamped flap mode and three specified
distributions on one authored prismatic beam. The displayed digits
describe the model enclosures. Material and attachment measurements,
higher or coupled modes, aerodynamic feedback, forced response, fatigue
and physical operation remain open.
[Frozen result](../../../../successors/blade-balanced-spin-v1/results/study.json) ·
[Verification](blade-balanced-spin-verification.json)
