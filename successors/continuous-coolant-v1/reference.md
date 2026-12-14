# Variable heat, signed rejection and continuous peak temperature

The parent [continuous buffer bounds](../continuous-buffer-energy-v1.0.1/reference.md)
define the required shaft/FC/buffer trajectory. Its exact-coefficient policy and
piecewise-linear maps supply continuous cell bounds on waste power
`H+B-P>=0`, with converter chemical input H, stored buffer withdrawal B and
shaft demand P. A fixed card fraction sends that waste power to coolant.
Ambient is constant within each original segment; there is no temperature
derating inside the declared map domain. These are invented T2 assumptions.

The positive lumped capacity C and conductance UA are the native executed
binary64 cooling-design values. They are frozen as numerical coefficients,
not physical uncertainty intervals or reconstructed material properties.
Initial coolant temperature equals the first scenario ambient, as in the
native model. The thermal equation is

```
C*T' = Q(t)-UA*(T-A),   C>0, UA>0.
```

Here Q is coolant heat input and A ambient, in W and K. A lower/upper Q bound
over a cell gives lower/upper constant-forcing comparison solutions for every
time in that cell. For h seconds, lambda=UA/C, e=exp(-lambda*h) and equilibrium
E=A+Q/UA,

```
T_end = e*T_start + (1-e)*E
integral(T dt) = K*T_start + (h-K)*E
K = (1-e)/lambda.
```

Use positive coefficient weights explicitly: writing the update as a difference
of two uncertain equilibria would unnecessarily inflate dependency error.
Constant-forcing comparison paths are monotone. Thus max(start upper,end upper)
is a valid whole-cell temperature upper bound, while endpoint lower bounds give
witness lower bounds on the true maximum. No sampled actual endpoint maximum
is substituted for the continuous peak. Carry the full ending interval into the
next cell/segment, including ambient discontinuities; never reset to ambient.

## Thermal energy boundary

Rejected heat is `UA*integral(T-A) dt`; negative values represent environmental
heat entering the coolant and are retained. Stored change is C*(T_end-T_initial).
The integrated balance is

```
coolant input = signed rejected heat + thermal storage change.
```

The primary independently encloses rejection through the temperature integral.
It intersects its integrated heat-rate bounds with the inherited per-level
total waste-heat bound times coolant fraction. Both enclose the same functional;
this reuses producer evidence rather than presenting it as a new observation.
The independent route computes its own rational converter/buffer/shaft totals
to obtain that tighter heat-input bound. Interval residual containment of zero
is not a point thermal trajectory or an empirical calorimetry result.

## Exponential bounds and independent route

The primary scales a nonnegative exponent down to at most 1/4, evaluates a
degree-40 alternating Taylor polynomial with an explicit next-term bound, and
squares outward to undo scaling. All elementary operations use the frozen
parent's directed Decimal60 kernel. Clamp only to mathematically proved [0,1]
exponential and [0,h] integral-weight domains. Arithmetic/source/derivation
remain trusted; no machine-checked formal proof is claimed.

The reference uses exact Fraction local map/dispatch bounds. It converts exact
exponent ratios outward to Decimal80, uses the correctly rounded library
exponential and adjacent representable values to bracket each endpoint. Python's
primary [Decimal documentation](https://docs.python.org/3.12/library/decimal.html#decimal.Decimal.exp)
specifies nearest-even exponential rounding, so setting a directed context alone
is not treated as an outward exponential proof. The separate reference thermal
recurrence uses directed 80-digit operations without importing the primary
temperature or exponential implementation. It shares the written model and
frozen source/producer rational map helpers, not a new experimental replication.

## Conditions and decisions

Reuse all six source profiles and three FC fractions, with two ambient histories:
the exact original and all segments at 320 K. The latter is an authored stress
at the upper edge of the native ambient domain, not a field observation. C, UA,
FC rating, maps and demand remain unchanged between ambient conditions.
The four inherited partitions are fixed before this capture. Intersect valid
level enclosures. Report a 0.05 K maximum-temperature width diagnostic separately
from the card's temperature comparison; do not refine or relax after outcomes.

An upper maximum at or below the card's 355 K number passes this model screen;
a lower maximum above it fails; overlap is indeterminate. This card number is
not a qualified physical temperature limit. Combine it with the independently
inherited buffer-resource assessment without clearing an unknown: either proven
failure fails the two-inequality screen, both passes pass it, otherwise remain
indeterminate. Complete installation/aircraft feasibility is still unassessed.

All thermal paths are required-demand trajectories. Where the legacy buffer
cannot support that demand, actual delivered shaft work and temperature remain
unknown. The two-screen analysis does not invent missing energy or fault
dynamics. It does not reselect the historical optimizer, qualify component
maps, infer heat-transfer coefficients or supply hardware/flight authority.
