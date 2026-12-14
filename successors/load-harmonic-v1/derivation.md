# Source-pattern harmonic response and certified residuals

The [equilibrated biharmonic residual paper](https://arxiv.org/abs/1705.07607)
provides related moment-reconstruction context;its public abstract was read on
2026-11-20. No full-paper reproduction,novelty priority or physical validation
is claimed. The following one-dimensional argument is derived directly here.

For a root-clamped test function,w(x)=integral_0^x(x-s)w''(s)ds and
w'(x)=integral_0^x w''(s)ds. Fubini therefore writes the entire weak residual
as r(w)=integral rho_v*w'',with rho_v defined in the protocol. Weighted Cauchy
gives |r(w)|<=R*sqrt(a0(w,w))<=R*sqrt(aOmega(w,w)). Piecewise rigidity and
curvature jumps cause no missing interface terms,because no integration by
parts across an interface is used. Free-tip imbalance is also included.

The inherited first-mode lower bound ell ensures
b(w,w)=aOmega(w,w)-nu²*m(w,w)>=(1-nu²/ell)*aOmega(w,w).
For the exact-minus-trial error e,b(e,w)=r(w);take w=e to obtain
||e||_a<=R/(1-nu²/ell). Finite-dimensional positive pivots alone cannot
replace that continuum coercivity gate.

At nu=0,static Galerkin orthogonality gives
||y0||_a²=||v0||_a²+||y0-v0||_a². Hence the static denominator lies in
[||v0||_a,sqrt(||v0||_a²+R0²)]. The two triangle inequalities for
(v_nu-v0)+(y_nu-v_nu)-(y0-v0)give the stated numerator bounds.
Division is allowed only when the lower static norm is strictly positive.
The zero forcing frequency is an exact equality of solutions. The zero
aerodynamic source pattern instead has an undefined relative denominator.

The old uniform operator norm supplies a valid upper bound for every load,
but its lower bound only proves the existence of a worst spatial pattern.
It cannot refute an error budget for a particular inherited q. This successor
uses only the old upper bound when intersecting its source-specific intervals.
Outside-domain source labels remain outside-domain even if their written
positive beam operators are mathematically solvable.

The broken-curvature basis is integrated twice from the root. It is globally
C1 and piecewise polynomial,so belongs to H2 with the correct geometric
conditions. Natural interface/tip conditions belong to the exact weak
solution,not to the admissible trial space. On a p-dimensional curvature
cell,phi has degree p+1,T has degree2,and the residual has degree at most p+3.
The independent kernel's(2p+3)node form quadrature,(p+3)node inner residual
quadrature and(2p+7)node outer quadrature are exact at these polynomial degrees.
Endpoint second derivatives use the declared integration cell's one-sided
value;physical integral values do not depend on interface point choices.

All source patterns are already exposed authored inputs. Their imposed
sinusoidal modulation is a new assumption,not a measured load spectrum.
The unchanged constant body-load solution cancels from the incremental
response difference;it does not enter the static aerodynamic norm used for
relative error. No actual rotor startup or operating response is reconstructed.
