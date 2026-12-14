# Three-way first-flap order

The three inherited rotating cases establish separate adjacent reversals.
Each adverse comparison sets the uniform blade at a different extreme.
Here each blade gets one admissible choice of bending rigidity and root
spring. The cases retain the matched mass profiles, geometry, centrifugal
law, and speed range of the [crossing study](../blade-order-crossings-v1/README.md).

Write (A,B,C) for the outboard force witness, uniform, and complementary
profiles. At fixed common rigidity and rotor speed, each first eigenvalue
ranges over a closed interval. The extrema occur at the constant lower
and upper bending-rigidity factors and corresponding spring extremes by
monotonicity of the Rayleigh minimum. A straight path between the two
parameter choices spans the interval by continuity of that minimum with
uniformly positive bending and spring stiffness.

The strict decreasing order (A>B>C) is attainable exactly when
(A_{\max}>C_{\min}), (A_{\max}>B_{\min}), and (B_{\max}>C_{\min}).
These inequalities put a value of (B) strictly between (C_{\min})
and (A_{\max}), including when the middle interval reduces to one
point. When the original outer order is strict for all admissible
choices, just three of the six strict permutations are possible. The
study checks which are attained at the registered common rigidity
and top speed.

The continuous certificate bounds (C_{\min}-A_{\max}) by the inherited
Temple residual method on closed rectangles. A fixed trial provides an
affine upper bound, and the residual lower bound is concave in the
common scale and squared angular speed when the Temple denominator
is positive. It therefore suffices to check their differences at the
rectangle vertices. The independent audit integrates the polynomials
in tip-oriented local coordinates. Point bisection uses monotonicity of
the extremal gap with joint scatter and stops if the registered method
cannot establish a strict sign. Since the adjacent reversals have
already been certified at the lower scatter, they remain possible
for larger scatter by inclusion of parameter sets.

The successor covers a parameterized beam and ideal linear boundary
spring using artificial mass profiles. The joint-scatter brackets apply
at the stated common rigidity and speed. They supply neither a
portfolio-wide minimum scatter nor physical joint tolerances.
