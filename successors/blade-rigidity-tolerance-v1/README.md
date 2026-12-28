# Flexural rigidity tolerance for the first flap frequency order

The [steady-spin study](../blade-balanced-spin-v1/README.md) orders
three line densities with the same mass, centroid and polar
inertia. Keep their geometry, density and centrifugal tension.
Let each profile's flexural rigidity independently lie within
`EI0 (1 ± e)` pointwise along the span. This study brackets the
largest symmetric deviation that preserves the nominal order at
every shared steady speed from 0 to 3,000 rpm. The interval is
a model sensitivity for the specified profiles.

In dimensionless curvature coordinates the numerator of the
frequency quotient is elastic bending plus centrifugal stiffness.
Increasing rigidity at any location increases the bending form.
For either adjacent pair, the worst order therefore has the
nominally slower profile at the constant upper rigidity and
the nominally faster profile at the constant lower rigidity.
These constant profiles belong to the pointwise range, so a
strict inversion at either pair of corners refutes robustness
even when spanwise variation is allowed.
[Rotating-beam formulation](https://ntrs.nasa.gov/api/citations/19740024170/downloads/19740024170.pdf?attachment=true)

For a constant rigidity multiplier `a`, let `x` denote the
speed-squared coordinate based on nominal rigidity. The
dimensionless frequency squared is `a s(x/a)`. Reuse the
parent's polynomial curvature trial and residual bound to enclose
it by an affine Ritz value and the same value minus `a d(x/a)`.
The defect is a convex quadratic divided by a positive affine
function, with a positive semidefinite numerator derived from a
squared norm. Its perspective in `(x,a)` is convex. For fixed
multipliers, the affine difference minus the higher mode's
defect is concave in `x`. Its minimum on a closed band occurs
at an endpoint. Check both endpoints using an outward bound on
π. Recursively halve indeterminate speed bands and generate
trials for their midpoint at the tested rigidity corners.
[Parent residual derivation](../blade-balanced-spin-v1/README.md) ·
[Temple–Kato estimates](https://arxiv.org/abs/math/0511408)

Reports retain the certified lower deviation, a strict reversal
at an upper deviation and the unresolved interval between them.
The full range of speeds is covered for the lower certificate.
Material measurements, geometry scatter coupled to density,
aerodynamics, higher modes and fatigue remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_tolerance.py replay --freeze-sha256 <pin>
python3.12 -B audit_tolerance.py --freeze-sha256 <pin>
```
