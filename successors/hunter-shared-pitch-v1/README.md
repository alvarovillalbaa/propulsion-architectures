# Shared-pitch bounds on Hunter's first bending mode

The [Hunter benchmark](../hunter-twisted-blade-v1/README.md)
models the same specimen at 0°, 20° and 40° pitch. In
blade coordinates the static stiffness and centrifugal
form are unchanged under a uniform pitch rotation. The
rotating-frame mass subtraction is a rank-one projection
in the transverse coordinate, repeated along the span.
Write `s = (rpm/60)²` and `lambda = f²` to express
the perturbation in squared-frequency units.

The lowest eigenvalue is concave in `s`. Its slope is
at least minus one because centrifugal tension contributes
a positive form and the subtracted mass projection has
operator norm one. The stationary spectrum is shared.
The difference between two directions' mass projections
has norm `abs(sin(theta-phi))`, so at equal speed their
lowest squared frequencies differ by at most
`s*abs(sin(theta-phi))`. The middle angular projection
also differs from the average projection at 0° and 40°
by norm `sin(20°)²`. The variational bound on the lowest
eigenvalue gives
`lambda(20°) >= (lambda(0°)+lambda(40°))/2 - s*sin(20°)²`.
The protocol rounds the two sine constants upward.

The linear programme represents all three curves at the
union of first-mode speeds and zero. Adjacent slopes enforce
the shape between knots. The objective uniformly expands
the squared frequency-reading windows by an additive amount.
Independent, shared-stationary and fully coupled fits measure
the effect of each set of restrictions. The two published
zero-speed numbers are calculated values and are kept by
source reference as comparisons.

For speed rounding, let `L,U` be the squared display
window and `e` the extra allowance. A reading can occur
at `t` in the admitted interval `[a,b]` around the
printed squared speed `s`. For `t >= s`, concavity and
nonnegative stationary value imply
`lambda(s) >= (s/t)*lambda(t)`. For `t <= s` the same
facts give `lambda(s) <= (s/t)*lambda(t)`. The slope
bound supplies the complementary side in each case.
Therefore a necessary printed-knot interval is
`[min((s/b)*L,L-(s-a))-e, max((s/a)*U,U+(b-s))+(s/a)*e]`.
Optimizing these relaxed windows gives a lower bound for
the independent-speed problem. The original printed speeds
remain admissible and furnish the upper shape witness.

The result tests shared constraints on the first measured
bending branch. It does not fit the blade's material or
mount parameters. [NASA technical note](https://ntrs.nasa.gov/citations/19710003548)
