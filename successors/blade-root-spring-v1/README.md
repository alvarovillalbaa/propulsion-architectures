# Blade first flap mode with a rotational root spring

Use the three density profiles, span and bending stiffness
from the [steady-spin study](../blade-balanced-spin-v1/README.md).
Keep root translation fixed and allow a root slope θ. The
dimensionless displacement is u(x) = θx + J²g(x), with
curvature g and integration J from the root. Write α = KL/EI,
where K is the root rotational stiffness, L is the span and
EI is the blade rigidity. This adds αθ² to the dimensionless
elastic energy. The tension term uses the full derivative
θ + Jg. Both mass and tension retain their original spanwise
profiles.
[Elastic beam boundaries](https://www.sciencedirect.com/science/article/pii/S0022460X1930255X)

For f = (θ,g), let p be its elastic form, z its tension form
and b its mass form. The stiffness numerator P = p + kz is
affine in the inherited speed-squared coordinate k. The
root terms of Bf and Cf are the values at the root of the
respective curvature fields. This follows by integrating
the test displacement x and its derivative 1.

Normalize with the elastic form D = diag(α,I). The trace
of the stationary mass operator in that norm is the old
curvature trace plus the exact second line-density moment
divided by α. Subtracting a stationary trial's inverse
Rayleigh quotient bounds the second inverse eigenvalue β.
Adding positive centrifugal stiffness cannot raise that
second inverse eigenvalue.

Define H = P Bf − b(D+kC)f. The inverse dynamic stiffness
is bounded by D⁻¹, so the squared Temple residual numerator
is bounded by the root component squared divided by α plus
the integrated squared curvature component. The resulting
lower bound on dimensionless squared frequency is

    P/b − ||H||²_(D⁻¹) / [b² (b − βP)].

The numerator of the defect is a squared norm of affine
functions of k. The defect is convex where its affine
denominator is positive. Subtracting it from the difference
of two affine Ritz values gives a concave lower bound on
the signed order gap. The corner with the smaller margin
certifies a band if both margins are positive. The audit
independently reconstructs each root term and the local
polynomial residual fields.

The clamped field is a subspace with θ = 0 at every tested
spring. Keep the inherited clamped point enclosures as
comparators. The modeled spring constants are sensitivity
inputs. A measured root support, blade damping and forced
response remain outside the study.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_root.py replay --freeze-sha256 <pin>
python3.12 -B audit_root.py --freeze-sha256 <pin> --study-sha256 <pin>
```
