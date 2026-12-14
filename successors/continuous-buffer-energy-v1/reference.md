# Continuous dispatch enclosures and their boundary

The [native AE-03 model](../../docs/references/model.md) prescribes shaft power
P(t), not a coupled aircraft trajectory. Its three drive efficiencies are
piecewise linear in P/P_peak. Auxiliary fraction a gives DC demand
`D=P*(1+a)/(eta_transmission*eta_motor*eta_inverter)`. All numerical component
values are invented T2 inputs. The earlier
[ramp screen](../ramp-envelope-v1/README.md) bounds peak buffer power only.

## Defined continuous policy

Fix the native executed binary64 converter rating R as a numerical input. With
target T(t)=min(D(t),R), upward rate r=R*ramp_fraction_per_s and initial FC output
zero, define the maximal output that never exceeds target and can rise at most
r. Downward curtailment is instantaneous. On a continuous target interval its
min-plus representation is

```
F(t)=min(F_start+r*t, inf over 0<=s<=t of [T(s)+r*(t-s)]).
```

At every target discontinuity first set F_start=min(F_previous,T_new_start).
State carries through all segments, including reserve; it is never reset at a
partition or mission transition. This is the assumed mathematical controller,
not a measured FC response or an arbitrary optimal dispatch. No buffer charging
or external energy source is added.

For a cell of duration h, enclose continuous demand by [D_min,D_max] and the
start state by [L,U]. Curtail start bounds against start demand/rating. Let
A=min(D_min,R). Throughout the cell,

```
F >= min(L,A)
F <= min(D_max,R,U+r*h)
F_end >= min(A,L+r*h)
F_end <= min(D_end,R,U+r*h).
```

The lower endpoint follows comparison with the constant lower target; the
upper endpoint follows target/rate limits. These bounds hold even when the
rational demand is nonmonotone inside a map span. They do not replace the
state with midpoint demand. A contradiction in the state bounds is an error,
not a reason to clip them into apparent agreement.

## Maps, power and energy

Each linear efficiency map reaches extrema over a load interval at its endpoints
or enclosed knots. Separate minima/maxima of each drive efficiency enclose their
product, without assuming the extrema occur together. Apply that enclosure to
P/(product efficiency), including a. The same construction encloses converter
efficiency over the FC output interval. Thus

```
buffer stored power B=(D-F)/eta_buffer
converter input H=F/eta_converter(F/R)
carrier withdrawal W=H/(1-storage_loss)
carrier storage loss S=H*storage_loss/(1-storage_loss).
```

Use nonnegative interval lower bounds for B: a negative subtraction bound is
intersected with zero because F<=D by the defined policy. No false curtailment
or charging is introduced. Efficiency inputs are confined to [0,1] using the
proved P<=P_peak and F<=R domains, not extrapolated maps. All maps have positive
values at most one, and auxiliary fraction is nonnegative; hence waste heat
H+B-P is nonnegative. Integrating constant lower/upper rate bounds times h gives
an enclosure of each continuous transfer, independent of any chosen quadrature
sample. Shaft work is the analytic linear-ramp integral.

Waste heat is enclosed as integral(H)+integral(B)-shaft_work and intersected
with nonnegativity. It covers all drive/conversion/buffer/auxiliary losses under
this model. It is not coolant temperature, rejected-heat history, a physical
heat map or a thermal feasibility decision. The boundary identity is

```
carrier withdrawal + stored buffer withdrawal
    = shaft work + waste heat + carrier storage loss.
```

Interval residual containment of zero is a consistency check. It does not make
separately attained extrema a joint realized trajectory or prove physical accuracy.
The earlier numerical first-law checks remain valid for their different midpoint
control paths; conservation alone cannot verify continuous dispatch fidelity.

Peak B receives a lower witness bound from both cell endpoints, using upper FC
state bounds, and an upper bound from its full cell range. With the card's fixed
usable specific energy e, usable fraction u and power density p, enclose
`m_required=max(buffer_energy/(e*u), peak_buffer_power/p)`.
Compare the native installed buffer with this interval without changing it.
Below the lower bound proves insufficiency in this model; above the upper bound
establishes these two buffer-resource inequalities only. Overlap is indeterminate.
This omits every other installation/thermal/aircraft constraint.

## Numerical interpretation and audit

Treat input binary64 values and the native executed rating as exact numerical
coefficients of this mathematical extension. That is not reproduction of every
native intermediate floating operation or an uncertainty model. Primary
Decimal60 arithmetic rounds every operation outward. Every segment starts with
ceil(duration/8 s) cells, refined by factors 1,4,16,64. Intersect valid level
enclosures; empty intersections are errors. A finest-level relative energy width
above the registered 1% diagnostic remains unresolved and is not retuned.

The independent route evaluates map endpoints/knots, policy-state bounds and
local transfers with exact Fractions. It accumulates local bounds with separately
directed Decimal80 operations to avoid unbounded common-denominator growth.
It checks containment for every mesh and the intersection. This is independent
implementation of the same written bounding argument, not an independent proof
library. Decimal/Fraction operations, source parsing and the derivation are
trusted. No fitted parameter, source campaign or physical law is inferred.

The constant-drive/constant-demand controls also admit closed ramp integrals.
Those authored tests check the policy and energy distinction. The main uses the
original nonlinear drive maps and native light mission as registered; it does
not silently substitute constant-efficiency maps for the actual question.
