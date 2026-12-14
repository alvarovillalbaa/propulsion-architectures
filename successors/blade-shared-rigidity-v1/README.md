# Common material rigidity and blade-to-blade scatter

This successor compares the same three moment-matched profiles, five
dimensioned root springs and steady speeds from 0 to 3,000 rpm as the
[independent-rigidity study](../blade-compliant-rigidity-v1/README.md).
A shared rigidity factor `A` ranges continuously from 0.9 to 1.1.
At a fixed common factor, the two profiles of an adjacent order vary
independently by a relative bending-rigidity band of ±`e`. The
minimum principle reduces the adverse comparison to constant
rigidity scales `A(1+e)` and `A(1-e)`. The common factor and band
are authored sensitivity inputs.

In original nondimensional units the stationary form is
`H(a,0)=a B + alpha C`, where `B` is bending and `C` the
root-angle form. Prestress adds `x G` for normalized speed squared
`x`. On each common-factor and speed rectangle, use the faster
profile's smallest rigidity multiplier `a_min` and zero speed
as a reference. The second inverse-eigenvalue bound at that
reference remains valid across the rectangle by monotonicity.
For any fixed trial, its Rayleigh value and form residual are
affine in `a,x`. With the reference dual norm, the squared
residual divided by the positive affine Temple denominator is
convex. An upper bound on that correction at all four corners
therefore suffices for the entire rectangle. At a corner with
`a >= a_min`, the reference dual-norm square is at most
`a/a_min` times that calculated in the stationary form at
`a`. [Temple–Kato form bounds](https://arxiv.org/abs/math/0511408)

Exact normalized trial polynomials are reused or recomputed as
needed on subdivisions. The comparison encloses normalized
speed squared using the inherited rational bounds on pi.
The search first finds a strict reversal at registered zero-speed
points on a 1 ppm grid. It attempts a continuous cover 8 ppm below
that reversal, and doubles the separation if needed. The interval
between the certified cover and strict reversal remains unresolved.

The result concerns a linear continuum beam and its first flap
mode. Material scatter, attachment response and flight qualification
remain unverified.
