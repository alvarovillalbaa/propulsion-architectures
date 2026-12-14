# Exact extension of a fixed coefficient point

This successor keeps the [coupled-efficiency class](../coupled-efficiency-v1/reference.md):
fixed printed J centers,coefficient boxes and authored regularity caps,with ideal
power everywhere AND globally strictly positive CP. It answers a new existence
question for a specified triple(x,t,p). A locally admissible triple need not
extend to any complete pair of functions in that class.

Let Tlo,Thi,Plo,Phi be the accepted feasible cone envelopes. Suppose x is in the
closed source span,Tlo(x)<=t<=Thi(x),and Plo(x)<=p<=Phi(x). For the unrestricted
Lipschitz class define

    Tstar(y)=max(Tlo(y),t-L*abs(y-x)),
    Pstar(y)=min(Phi(y),p+L*abs(y-x)).

For the nonincreasing Lipschitz class replace the respective cones by

    t-L*max(y-x,0), and p+L*max(x-y,0).

Each max/min preserves continuity,the common slope cap and the declared shape.
The anchor interval conditions ensure the anchored cone never crosses the
opposite feasible source envelope;equivalently it satisfies every source box.
Thus both constructed functions are source-admitted and attain exactly t,p at x.
Every other admitted function with those anchor values obeys T>=Tstar and
P<=Pstar. The ideal load F(y,max(T,0))is nondecreasing in T. Therefore an anchored
pair satisfying the ideal gate exists iff(Tstar,Pstar)passes everywhere. The
necessity direction is a complete-function impossibility theorem,not merely
failure of one arbitrary interpolant. A strict gate violation at one rational
y excludes every extension of the same(x,t,p). It does not exclude other anchors
or prove that an efficiency supremum below the old relaxation has been found.

For p>0,the upper anchored cone is everywhere at least p in both shape classes.
Phi is everywhere positive,so Pstar>=min(p,minPhi)>0. This establishes the strict
denominator contract globally. For a fixed positive x,t,feasibility is monotone
in p because Pstar is monotone in p. The source upper endpoint p=Phi(x)gives
Pstar=Phi and always passes by the accepted all-thrust/Phi theorem. The ideal
load at the positive anchor forces the minimum feasible p strictly above zero.
Continuity on the compact span makes the feasible power interval closed and
the minimum attainable. The study brackets that minimum within2^-32CP using
strict lower duals and a complete upper extension;it does not globally optimize
over all choices of x,t.

The [protocol](protocol.json) freezes three exposed-parent seed rules. A rational
pointwise proposal uses the old relaxation's strict local dual and exceeds its
lower efficiency bound before the extension check. A second seed balances local
ideal power against the source lower power near the parent's best complete point.
The third is that old complete point itself. Replacing its old functions by
Tstar,Pstar preserves the gate by ordering,so its anchor power is a feasible
upper endpoint. Minimizing that power can only improve its rational efficiency
witness. Hence the new best lower bound never worsens the accepted parent bound.
The old continuous upper relaxation remains valid and unchanged;any residual
gap remains an unresolved global whole-function question.

All max/min crossings,anchor kinks,source knots and thrust-zero crossings are
included. The primary uses accepted cubic stationary-point arithmetic. The new
audit reconstructs affine geometry separately,checks source-envelope bounds at
every endpoint,continuity,shape and anchor values,and uses accepted independent
Bernstein gate arithmetic. Opposite rational pi bounds verify strict obstruction
points. Seed calculations and actual rational anchor efficiencies are read back.
Accepted source/cone/gate proofs and legacy arithmetic are explicitly shared or
reused by hash;the new constructor/optimizer is not imported by the audit. The
written theorem remains a shared dependency and this is not a formal proof checker.

No new measurement,untouched holdout,metrology,specimen identity,geometry/RPM/
material effect or physical uncertainty follows. The ideal steady incompressible
axial disk has no swirl or practical loss model. No physical efficiency optimum,
native map,aircraft,installed-system,hardware qualification,source rights or
operating authority is established. The [study](results/study.json) and
[audit](results/audit.json) preserve the complete query denominator and outcomes.
