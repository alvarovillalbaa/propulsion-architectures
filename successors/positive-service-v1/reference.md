# Positive useful-power service within the admitted propeller curve classes

Keep the [parent source class](../unit-ceiling-v1.0.1/reference.md) and the
[complete anchored extension theorem](../anchored-curves-v1/reference.md).
The new service variable is q=J*CT, the dimensionless useful-power coefficient
in eta=J*CT/CP. It is not thrust alone or a physical mission requirement in W.
Converting it to physical service would require qualified operating scales.
The four authored floors are sensitivity inputs, not equipment observations.

For a floor sigma>0, optimize the efficiency peak over admitted whole curves
AND evaluation points with J*CT>=sigma. The floor applies at the evaluation
point only. It does not require service at every J, provide a mission history
or demand a positive floor on the full thrust function.

## Exact continuous service capacity

Every admitted thrust function T satisfies T<=Thi. Thus the useful-power
coefficient at every point is bounded by

    Smax = max_J J*Thi(J).

On an affine upper-envelope piece Thi(J)=a*J+b, this is a quadratic. Its maximum
is attained at a piece endpoint or an interior concave vertex. The exact rational
maximum across all cells therefore supplies a continuous upper certificate,
including the intervals between printed samples. Choose the smallest maximizing
J=x when there are ties.

The source-class upper power Phi is compatible with the admitted thrust curves
under the accepted ideal gate. The new study explicitly constructs the complete
anchored curve through T(x)=Thi(x), P(x)=Phi(x) and rechecks every gate/source
cell and globally strictly positive power. It attains x*T(x)=Smax. Hence Smax
is the exact whole-class capacity under the stated assumptions, not merely an
upper envelope relaxation. The compatible classes have Smax>0.

For every positive floor, a full admitted curve has a service-qualified point
if and only if sigma<=Smax. Equality is admitted. A greater floor is impossible
throughout the class. Source-incompatible queries remain a separate refusal,
with no invented capacity or performance result.

## A uniform gap below unit efficiency

Write F(J,T)=T*(J+sqrt(J²+8T/pi))/2 for T>=0, on the positive compact J support.
At a service-qualified point T>0 and the ideal gate gives CP>=F. Therefore

    eta <= 2/(1+sqrt(1+8*T/(pi*J²)))
        <= 2/(1+sqrt(1+8*sigma/(pi*Jmax³))) < 1.

Unlike strict pointwise subunit values with vanishing service, this is one
strictly subunit upper bound for every curve and qualified point in the entire
class. Jmax is the right endpoint of the observed source support, not an
extrapolated operating range. The primary encloses the analytic cap using
rational pi and 128-bit square-root bounds. The audit checks those root
inequalities directly. The analytic cap's interval is not the actual optimum's
enclosure; its upper endpoint is a valid upper bound. Intersect it with the
accepted parent efficiency upper bound, which remains valid on the subset.

## Constructive efficiency lower witnesses

At the fixed capacity-maximizing x, let t=max(Tlo(x),sigma/x). For every admitted
floor this t is positive and no larger than Thi(x). The accepted anchored
extension theorem gives a complete curve with p=Phi(x). Minimize the required
anchor p by full-curve gate bisection within the source interval to an absolute
2^-24 CP bracket. The upper endpoint is a complete strictly positive-power
curve; the lower endpoint has a strict nonextension obstruction unless it is
the exactly admitted source lower endpoint. The actual anchor efficiency x*t/p
is a lower bound for the service-constrained whole-class peak supremum.

This does not optimize every J and T. The reported interval combines this
complete lower witness with a whole-class upper bound, and retains its gap.
No exact global efficiency optimum or maximizing curve is inferred. Although
the true service-constrained supremum cannot increase as sigma increases,
individual lower witnesses selected at different t need not be monotone.

## Evidence boundary

The [protocol](protocol.json) freezes four absolute dimensionless service floors
on all 432 exposed source queries, producing 1,728 views. It retains incompatible
source cases and exceeded-capacity refusals. The six UIUC bodies and 106 signed
rows, printing/error/regularity hypotheses and both shape classes are unchanged.
No new measurements, independent empirical confirmation or untouched holdout
are created by imposing a new authored constraint.

The separate audit reconstructs source envelopes/geometry without importing the
new primary optimizer, verifies full quadratic capacity duals and their attaining
curves, all new upper curves and strict lower obstructions, exact service and
efficiency ratios, root enclosures and the strict cap. Accepted source/cone proofs,
pi/gate arithmetic and written theory remain shared. The inherited exact-sign
fallback preserves the earlier closed-contact correction; the new audit retains
independent Bernstein arithmetic. This is not a formal proof checker.

The result qualifies this ideal model and its authored classes only. It does
not establish measured efficiency, calibrated source uncertainty, specimen
identity, material/RPM effects, mission service in physical units, native map
admission, aircraft feasibility, hardware readiness, source rights or operating
authority. All earlier versions, failures and outcomes remain unchanged.
