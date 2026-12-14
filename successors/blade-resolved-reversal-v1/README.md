# First-flap reversal at finite reading resolution

The [strict reversal study](../blade-domain-reversal-v1/README.md)
requires both adjacent first-flap frequency gaps to change sign.
This extension requires that the reversed order remain identifiable
with ±0.01 Hz additive error per reading. Each reversed adjacent gap
must exceed 0.02 Hz. The error limit is an authored sensitivity.

Let A, B and C be the outboard-force, uniform and complementary
profiles. At one common speed and bending scale, independent material
and root stiffness choices give attainable frequency intervals. Write
`Amax` for the maximum A frequency and `Cmin` for the minimum C
frequency. A resolvable reversal requires `Amax − Cmin > 0.04 Hz`.
It is sufficient at that same setting when `Amax − Bmin > 0.02 Hz`
and `Bmax − Cmin > 0.02 Hz` also hold. The B frequency varies
continuously along the line between its two corners, so one B
setting lies strictly between the two separation bounds.

The inherited continuous Rayleigh and residual forms bound the
signed difference of first eigenvalues across a rectangle in common
rigidity and speed. To bound a difference in hertz, divide the
eigenvalue difference by the sum of the two eigenvalue square roots
and apply the common hertz factor. For the upper outer-gap bound,
monotonicity in common bending and speed puts the smallest individual
modes at the rectangle's lower corner. Local Ritz and Temple bounds
enclose their roots there. At a single attaining point, upper mode
roots give conservative lower gap certificates. Square roots and
the hertz conversion use outward rational bounds.

A complete rectangle cover excludes a resolvable reversal at the
registered joint allowance and smaller allowances. The retained
attaining point supplies the upper endpoint. Unclassified queries
remain in the ledger. Materials scatter, root stiffness and the
measurement error model remain authored assumptions.
