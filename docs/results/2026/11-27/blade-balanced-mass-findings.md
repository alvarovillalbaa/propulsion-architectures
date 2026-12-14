# Equal blade mass and balance leave different section loads

Fixed total mass and center of mass fix both root load coefficients
in the authored straight radial blade. Every admissible distribution
gives N/ω² = **0.096228 kg·m** and M/a = **0.078732 kg·m** at the root.
Here ω is angular speed and a is a uniform transverse acceleration.
The test adds 58.32 g of nonstructural mass to the inherited 291.6 g
load-bearing beam and caps its local line density at twice the added
uniform density.
[Frozen study](../../../../successors/blade-balanced-mass-v1/README.md) ·
[NACA equilibrium reference](https://ntrs.nasa.gov/citations/19930081038)

At three quarters of the span, the maximum increase in the
centrifugal-force coefficient is exactly **16⅔%** if only mass and
balance are fixed. Also fixing polar inertia leaves a certified
range of **8.394–8.692%** for that maximum. A density that meets all
three moments attains the lower witness used in that range.

| Span location | Load coefficient | Mass and balance, maximum increase (%) | Also fixed polar inertia, maximum increase (%) |
| --- | --- | ---: | ---: |
| One quarter | Centrifugal force / ω² | 1.781–1.782 | 1.275–1.335 |
| One quarter | Mass-proportional bending moment / a | 1.851–1.852 | 1.165–1.249 |
| Half | Centrifugal force / ω² | 4.818–4.929 | 4.818–4.911 |
| Half | Mass-proportional bending moment / a | 8⅓, exact | 1.967233…, exact expression |
| Three quarters | Centrifugal force / ω² | 16⅔, exact | 8.394–8.692 |
| Three quarters | Mass-proportional bending moment / a | 16⅔, exact | 10.493–11.236 |

Intervals enclose each maximum with an attainable witness and a
continuous upper bound, rounded outwards. The reference places the
same added mass uniformly. Replacing any feasible density fraction
with its complement preserves all specified moments and gives the
opposite change from that reference.

An analytic follow-up to the numerical study gives the exact
midspan bending limits. Fixing inertia changes the maximum
departure from **1/12** to **(√5−2)/12** of the uniform-trim value.
The result follows by symmetrizing the density and locating a
saturated interval in distance from midspan.
[Midspan derivation](../../../../successors/blade-balanced-mass-v1/midspan.md)

The audit checks 48 discrete primal and dual identities against
continuous root enclosures, plus eight root or tip controls. The
largest remaining numerical gap is below 0.742 percentage points.
These bounds describe stationary equilibrium under an authored mass
cap. Load-bearing changes, attachments, fatigue, aeroelastic
response and material allowables remain open.
[Verification](blade-balanced-mass-verification.json)
