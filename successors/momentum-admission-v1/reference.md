# Continuous ideal-disk admission and a uniform discrepancy

This successor reuses the frozen cone functions and compatibility proof in
[efficiency-envelope-v1](../efficiency-envelope-v1/README.md). It asks one new
question: does a whole admitted coefficient-function class intersect, or lie
inside, a conditional actuator-disk power gate? No source row, earlier numerical
outcome, regularity hypothesis or empirical uncertainty is changed.

NASA Glenn's [momentum derivation](https://www.grc.nasa.gov/www/k-12/airplane/propanl.html)
and [thrust discussion](https://www.grc.nasa.gov/www/k-12/airplane/propth.html),
read2026-11-19, motivate the ideal axial streamtube assumptions. The following
nondimensional gate and class theorems are derived here. Those pages explicitly
omit practical propeller losses. No fetched source body is redistributed.

With disk area A=pi D^2/4,freestream V=nDJ and induced speed vi=nDu,
momentum balance gives CT=(pi/2)u(J+u). Ideal shaft power is thrust times disk
speed,so CPideal=CT(J+u). For t=max(CT,0) this becomes

    F(J,t)=t*(J+sqrt(J^2+8t/pi))/2.

The gate is P>=F for J>=0. It assumes steady,incompressible,unbounded axial flow,
no swirl and no practical loss. For negative signed CT this study explicitly
uses the t=0 continuation and requires P>=0;it does not model windmilling.
Zero P is allowed when t=0. Consequently this gate differs from the parent's
globally strictly positive power efficiency class. No sharp new efficiency
range,negative-thrust physics or complete realizable propeller class is claimed.

F is nondecreasing in t. Every source-admitted T,P lies between feasible complete
cone functions Tlo,Thi,Plo,Phi. Thus an admitted pair satisfying the gate exists
iff(Tlo,Phi)passes on the entire interval. Every admitted T has an admitted P
iff(Thi,Phi)passes. Every admitted pair passes iff(Thi,Plo)passes. Necessity uses
the feasible extremal functions themselves;sufficiency uses pointwise ordering.
The fourth pair(Tlo,Plo)is recorded as an additional diagnostic. These corner
tests are justified by the theorem,not an assumption that arbitrary nonlinear
uncertainty sets are determined by their corners. A passing gate is only a
necessary ideal-model power consistency condition,not physical realization.

For a fixed corner define delta*=max(0,max(F-P)). Every uniform CP increase
delta>=delta* passes,and none below passes. It preserves continuity,Lipschitz
cap and monotone shape. The exact largest increase allowed by the source upper
envelope is slack=min(Phi-P),an affine endpoint minimum on complete common
cells. Hence a constant repair remains in the original class iff delta*<=slack.
The calculation reports certified brackets of width at most2^-40. A strict
pointwise violation at delta_lower proves a lower bound;global feasibility at
delta_upper proves the upper bound. Borderline repair comparisons remain
unresolved. Failure of constant repair alone does not exclude nonuniform power
changes or a different T. These discrepancies are dimensionless diagnostics,
not new error bars or an engineering power recommendation.

For P>=0,t>=0 the gate is equivalent to

    q=P^2-J*t*P-(2/pi)*t^3 >=0.

The other quadratic root in P is nonpositive. Checking P>=0 separately prevents
admitting its negative branch. On a cell where clipped t and P are affine,q is
cubic. All envelope knots and CT zeros are included. The primary covers endpoints
and every derivative root with rational128bit root brackets. The separate audit
uses direct polynomial coefficients and Bernstein subdivision of whole cells.
Since t>=0,using an upper bound for2/pi yields a sufficient nonnegativity
certificate;its lower bound yields a strict violation certificate. Two distinct
Machin-series term counts produce rational enclosures. The accepted parent and
written theory are shared;these checks are not formal verification of physics.

The [protocol](protocol.json),[freeze](freeze.json),[study](results/study.json)
and [audit](results/audit.json) preserve all queries and first outcomes. Source
printing is not metrology,and pooling does not establish specimen identity or
causal RPM/material effects. No native component,aircraft,installation,hardware,
source rights,physical validation or operating permission follows.
