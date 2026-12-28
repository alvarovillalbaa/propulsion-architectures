# Efficiency over admissible coefficient functions

We retain the six exposed UIUC bodies and the
[fixed-center regularity model](../curve-compatibility-v1/reference.md).
The printed J centers are shared exact mathematical coordinates for CT/CP.
Only their ordinate printing boxes and the inherited extra allowance epsilon
are used. This is a new observable question; it does not transfer the moving-J
quantifier from shared-coordinates-v1. Both old results remain unchanged.
No error budget, slope cap, specimen identity or physical covariance is inferred.

For one channel let d(i,x)=|x-x_i| for ordinary Lipschitz functions, and
d(i,x)=max(x-x_i,0) for nonincreasing Lipschitz functions. Define

    lo(x)=max_i(l_i-epsilon-L*d(i,x)),
    hi(x)=min_i(u_i+epsilon+L*d(x,i)).

The directed triangle inequality shows both envelopes have the required shape
and slope. The source pair inequalities imply they fit every original interval.
Every other admitted channel function lies between them everywhere. Their
pointwise bounds are therefore simultaneously attained by entire functions.
Feasibility is exactly epsilon>=max(0,max_(k,i,j)(l_i^k-u_j^k-L*d(i,j))/2).
All rows, including negative thrust, remain in these conditions.

Use the positive-part diagnostic eta_plus=J*max(CT,0)/CP for globally strictly
positive power coefficient. This clips only the objective, not source fitting.
Every source CP upper ordinate is positive. Consequently the upper power
envelope Phi is strictly positive over the entire closed support. When the
source constraints are feasible, (Tlo,Phi) minimizes eta_plus at every J, so

    inf_(admitted pairs) max_J eta_plus = max_J J*max(Tlo(J),0)/Phi(J).

This infimum is attained by that one pair of whole functions. For the upper
side choose Thi and power max(Plo,delta), with delta>0 no larger than the
minimum Phi. Clamping preserves both regularity classes and all interval
constraints. As delta tends to zero, this family establishes sharpness of
the upper peak supremum. If any J>0 has Thi(J)>0 and Plo(J)<=0, its efficiency
at that J diverges. The witness proves an unbounded mathematical model class;
it does not assert a physical propeller can exceed unit efficiency.

Otherwise, restrict attention to positive-thrust cells. Plo is positive in
their interior. Negative-power lower envelopes in nonpropulsive portions do
not obstruct the positive-power approximants. At a boundary where thrust and
power lower vanish together, a removable one-sided ratio can determine a finite
supremum. At J=0 a vanishing power can also cancel the leading J. The exact
point may have zero diagnostic while its limiting value is positive, so a
supremum is not silently labelled an attained optimum.

On each affine cell CT=aJ+b, CP=cJ+d, with positive CP and CT, the derivative
of J*CT/CP has numerator acJ²+2adJ+bd and derivative2aCP. If a<0 it has at most
one interior maximum, present exactly when endpoint signs cross from positive
to negative. If a>=0 any interior stationary point is a minimum or flat case.
Thus all endpoints, removable one-sided limits and these unique maxima cover
the entire support. The primary uses rational bisection; actual rational probes
give constructive lower peak values and interval corners give upper values.
The auditor uses independent exact discriminant square-root enclosures.

The lower peak range endpoint is a minimum over the admitted curve class;
the upper endpoint is a supremum. Neither bounds the physical apparatus unless
the hypothetical coordinate/error/regularity model is independently supported.
No constraint eta<=1 or ideal-disk power inequality is imposed here. Values
above1 or unbounded ranges show the insufficiency of these uncoupled empirical
shape assumptions for physical admission. They do not invalidate the source
measurements or establish losses, material behavior, Reynolds causes or hardware.

Source parsers and coefficient definitions are reused from accepted pinned
ancestors; the new audit imports no primary envelope constructor, optimizer or
bisection. It checks every cone against all original source cones, complete
coverage and all global candidates. Written extension mathematics and source
records remain shared. No formal proof assistant or physical validation follows.
All data are exposed; no new download, confirmation, raw copy or native map
admission. The fixed affine-interpolant parent maxima remain a separate result.
