# Peak efficiency with ideal power coupling

This extension intersects the [accepted source cone classes](../efficiency-envelope-v1/README.md)
with the [ideal axial-disk gate](../momentum-admission-v1/reference.md) AND globally
strictly positive CP. The latter is an additional condition relative to the
closed nonnegative gate. Signed CT remains in source constraints;the objective
is eta_plus=J*max(CT,0)/CP over the closed observed union span. All hypotheses
remain conditional and all317incompatible source queries stay in the denominator.

The minimum achievable peak remains the old minimum. For any source-admitted
T,P,pointwise ordering gives J*max(Tlo,0)/Phi<=eta_plus. The accepted gate study
proves(Tlo,Phi)passes everywhere,and Phi is globally strictly positive. Hence
that entire pair attains the lower envelope even after coupling. Its accepted
peak bracket is reused,not relabelled as a new independent numerical proof.

Write F(J,t)=t*(J+sqrt(J^2+8t/pi))/2 for t>=0. For positive t and J,ideal power
implies eta_plus<=H=2J/(J+sqrt(J^2+8t/pi))<1. Nonpositive thrust gives eta_plus=0.
This bounds every admissible pair,including classes whose earlier unconstrained
supremum was unbounded. It does not establish that a unit supremum is attainable.

For0<r<1,a local eta>r requires P<Jt/r and P>=Plo. The ideal condition also
requires t<B=(pi/2)*J^2*(1-r)/r^2,obtained by solving H>r. Taking the local source
thrust interval into account,existence requires all of

    Thi>0, J*Thi>r*Plo, Tlo<B, Plo<(pi/2)*J^3*(1-r)/r^3.

Conversely these strict inequalities permit a positive t in the closed source
interval with t>r*Plo/J and t<B. If that interval is a singleton,its positive
point satisfies the same strict conditions. Choose a P between max(Plo,F)and
Jt/r. The accepted Phi gate theorem for every T ensures its upper bound does
not obstruct this local choice. Thus these tests characterize a pointwise
relaxation. They do not ensure the local choices extend together to full source-
admitted coefficient functions with the required slope/shape.

To prove an upper bound r,cover every J by one of the complementary inequalities:
Thi<=0;r*Plo-J*Thi>=0;Tlo-B>=0;or Plo-(pi/2)*J^3*(1-r)/r^3>=0. On common affine
cells these are linear,quadratic or cubic. A rational upper pi enclosure makes
the latter two sufficient. A strict dual at a rational J uses the opposite pi
enclosure. Primary stationary-point bounds and a separate exact quadratic-
vertex/cubic-concavity audit verify complete support,including cell boundaries.
Subdivided cover leaves must have no gap or overlap in each original cell.
For r=0,the Thi<=0 cover proves a zero relaxation;for r=1 the universal ideal
inequality proves the ceiling directly. No ratio is evaluated at zero power.

Whole-curve lower witnesses use a different construction. For each declared
alpha take Talpha=(1-alpha)Tlo+alpha*Thi. For beta in[0,1]take Pbeta=(1-beta)Plo+
beta*Phi. Convexity of the source regularity/box constraints keeps each pair in
the original class. Check the ideal gate on every affine cell and enforce a
strict positive power floor min(2^-40,minPhi/2). Beta=1always passes by the
accepted parent theorem. The frozen finite search supplies feasible curves,
not a proof that these five blends maximize peak efficiency. Actual rational
J/eta witnesses give lower bounds on the whole-curve supremum;the upper
relaxation gives its upper bound. Report the gap,with a declared1e-4resolution
label only when that entire certified gap is small enough. Any larger gap
remains unresolved,even when the arithmetic reproduces exactly.

The [protocol](protocol.json) separates these proof boundaries. The source/cone
proofs,old minimum and both legacy gate arithmetic modules are explicitly reused
by immutable owner hashes. The new audit imports no new primary optimizer;
shared written theory and parent assumptions still remain common dependencies.
These are neither calibrated propeller uncertainties nor physical attainable
efficiencies. No native map,aircraft,installation,material/RPM effect,source
rights,hardware qualification,formal proof checker or operating permission
follows. No source body is newly acquired or redistributed.
