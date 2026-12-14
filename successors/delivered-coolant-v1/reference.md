# Finite resources and delivered shaft service

This is a successor of the exposed continuous buffer and coolant studies.
It changes the trajectory boundary, preserving their code, inputs, failures and
required-demand findings. All component curves are invented T2 fixtures.

For the original installed shaft peak, DC demand is
`D(P)=P(1+a)/(eta_transmission(P)*eta_motor(P)*eta_inverter(P))`.
The unchanged command follows `min(D(P_requested),R)` with upward slew `r`,
instantaneous downward curtailment and zero initial output, as defined by the
parent lower-envelope solution. It continues as a counterfactual command after
fuel depletion. Actual FC output is this command while remaining carrier energy
is positive, then zero permanently. Chemical rate is `H=F/eta_converter(F/R)`;
carrier withdrawal rate is `W=H/(1-loss)`.

Buffer stored-power request is `min(max(D-F,0)/eta_buffer, installed_W)`.
It is supplied while remaining usable buffer energy is positive, then zero.
Both inventories start full, carry through every segment including reserves,
and cannot recharge or restart. Carrier capacity uses the original executed
native carrier mass times its executed native effective specific energy
`energy_J_kg*usable_fraction*(1-degradation_fraction)`. The resulting binary64
capacity, original executed buffer capacities, C, UA and rating are treated as
exact coefficients of this real-valued model, not measured hardware values.

Delivered DC is `F+eta_buffer*B`, bounded above by required DC. Invert `D(P)`
at that delivered DC. Efficiency must follow delivered load, not requested load.
For `g=eta_transmission*eta_motor*eta_inverter`, the derivative sign is
`g-x*g'`. Rational interval products and derivative sums on 16 fixed subspans
of each common map span give a sufficient strict positive lower bound. Failure
to prove it is a refused domain. Rational bisection gives a 48-step shaft-power
bracket (width at most installed shaft peak / 2^48). No root estimate is promoted
to an exact point. Above-domain *bound corners* may be clipped to the peak
because the actual delivered DC never exceeds requested DC in the admitted domain.

Each cell inherits valid command and demand enclosures. Actual carrier use is
`min(start,integral W_command)`; the command does not depend on fuel state.
Analogously buffer use is `min(start,integral capped_request)`; capped request
depends on actual FC but not buffer state. Interval versions bound each
functional. Remaining inventory is the positive part of start minus potential
use. A proven sufficient inventory gives the full pointwise rate; a proven
empty one gives zero. An uncertain depletion gives `[0,rate_upper]`. This bounds
the unknown within-cell shutdown; no averaged output is reused as pointwise heat.

When the buffer can cover the full residual request throughout a cell, shaft
service is exactly the requested trajectory and unmet energy is exactly zero.
Otherwise inverse DC bounds and requested support bound delivered and unmet
shaft energy. Refined boxes enclose the same continuous trajectory, so their
intersection is valid. Numerical widths and service predicates are separate.

Waste rate is `H+B-P_delivered`, nonnegative by dissipative efficiencies and
nonnegative auxiliaries. Its coolant fraction feeds the original comparison ODE
`C*T'=Q-UA*(T-A)`. Both ambient histories share identical power/inventory physics.
First ambient initializes T; state carries across later ambient jumps. The
unchanged primary exponential and thermal comparison kernel bound continuous
maxima, final state and signed rejected heat. Inventory-derived energy identities
tighten the integrated heat boxes; they do not assert jointly attainable corners.

Ledger: carrier withdrawal + buffer withdrawal = delivered shaft + carrier
storage loss + other/exhaust heat + signed coolant rejection + coolant storage.
Unmet shaft energy is a service diagnostic, not an energy input or loss.
All thermal/system residual intervals must contain zero. Inventory use cannot
exceed initial capacities, and final inventories stay nonnegative.

The Decimal80 cross-check uses separate arithmetic, rational map extrema and the
parent's independently implemented exponential. New dispatch, depletion,
monotonicity and inverse control flow are shared with the primary implementation.
It detects arithmetic/thermal disagreements and supports the authored analytic
controls; it is not independent verification of that shared model or a formal
proof assistant certificate. Exact replay checks reproducibility only.

No aircraft mass/load feedback, voltage/current/startup, thermal derating,
fuel-cell starvation transient, idle consumption, recharge, physical fuel/tank,
electrochemical or installation qualification is modeled. A cooler underpowered
mission is not a successful aircraft mission. Original rating/installation gates
remain unassessed; no optimizer or legacy feasibility label is transferred.
