# Blade rigidity uncertainty with elastic root restraint

Combine the [root-spring model](../blade-root-spring-v1.0.1/README.md)
and the [clamped rigidity comparison](../blade-rigidity-tolerance-v1/README.md).
Use the same three mass profiles and five common physical spring
stiffnesses. At each spring, vary each profile's flexural rigidity
independently within the pointwise band EI₀(1 ± e). Keep the mass,
centrifugal tension and dimensioned spring stiffness fixed. Check
strict first-flap frequency ordering at every common steady speed
from 0 to 3,000 rpm.

The minimum principle makes the worst adjacent order occur at
constant rigidity corners. The slower profile uses 1 + e and
the faster profile uses 1 − e. These constant rigidity profiles
belong to the allowed band. A strict opposite order at one
speed and at these corners is an admissible counterexample.

For a constant rigidity multiplier a, normalize the model by the
new rigidity. The effective spring is α/a and the speed-squared
coordinate is x/a, where α = KL/EI₀ and x is normalized by EI₀.
Multiply the resulting squared-frequency quotient by a to express
it in the original common units. A stationary trace minus a
Rayleigh quotient bounds the second inverse eigenvalue. Each
Temple defect is convex in x at the chosen rigidity and spring.
Endpoint comparisons certify a whole speed band. If needed, split
a band and recalculate its polynomial trials. [Form bounds](https://arxiv.org/abs/math/0511408)

For a fixed polynomial trial, elastic energy is affine in the
effective spring t. Multiplying the residual numerator coefficients
by t removes the inverse spring term. Their respective degrees in
t are at most three, two and one. The solver uses exact interpolants
of these polynomials to reuse archived trials while searching.
The audit reintegrates the decisive forms on the density spans.

The grid spacing is 0.1 parts per million of nominal rigidity.
Report the certified lower bound and first established strict
reversal bracket for each spring. Preserve any unresolved range.
The spring values and density cards are authored inputs to a
continuous beam model. Attachment measurements, dynamic support
behavior and qualification remain open.
