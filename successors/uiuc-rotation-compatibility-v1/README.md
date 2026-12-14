# Can a rotation correction reconcile the UIUC advancing sweeps?

Pair the two archived advancing runs for each of the three nominal
propeller labels. A positive relative rotation multiplier `g` on
the higher-RPM run changes `(J,CT,CP)` to
`(J/g,CT/g²,CP/g²)` at fixed corrected thrust, torque, velocity,
density and diameter. Shaft power derives from torque and rotation.
Compare overlap of the two channels' interpolation bands on a single
fixed strip for each pair, inside both runs for the entire gain range
and all permitted printed J shifts.
[UIUC Volume 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html) · [Brandt and Selig](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf)

One factor widens both coefficient half-last-decimal intervals. With
fixed printed J, linearly interpolate each run's upper and lower
bounds. At any feasible gain, the common coefficient functions can
be constructed by intersecting the bands at the union of knots and
interpolating inside the intersections. A more permissive test allows
individual J shifts inside the original display boxes. For each
source segment, independently move its two endpoints and propagate
the extreme attainable interpolation weights at each query J. Their
pointwise envelopes contain every interpolation with permitted J
placements. An exclusion with these envelopes covers all such
placements.

In each gain interval between knot crossings, the active piecewise
linear comparisons have quadratic numerators after multiplying by
`g²`. A strictly positive minimum of any one gap across a closed
gain cell excludes that cell. A complete cover proves a lower bound
on the necessary widening factor. With an explicit common curve
at fixed printed J, it brackets the overall requirement. The audit
reconstructs the movable-coordinate bands from the edges of their
segment quadrilaterals and checks the gap polynomials from rational
point evaluations.

The study concerns a one-factor, post-reduction comparison of the
published sweeps. Instrument calibration, isolated Reynolds effects
and specimen correspondence remain open.
