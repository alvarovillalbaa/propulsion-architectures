# Displaced-radius load, static feedback and the axial spin tangent

This successor starts from the [parent two-field energy](../axial-torsion-v1/reference.md).
The selected sectional extension/torsion law and reference-radius load are
documented in [Möhren et al., sections 2.1.3 and 3.1, equations 5 and 22](https://link.springer.com/article/10.1007/s13272-024-00737-7).
Those sections were inspected. Their experimental validation does not validate
the present blade. The extension-feedback model and bounds below are derived
here; they are not attributed to that paper's reference-load approximation.

## Energy and equations

Retain the inherited uniform rectangle, reference coordinate s=x/L, root
radius ratio r=r0/L, root pitch beta and prescribed spin Omega. Let w=u/L,
q=theta', d=Ip/(A L²), chi=EIp/GJ and kappa=rho Omega² L²/E. All primes in
this note differentiate s. The existing eta, cubic coefficient b and time
scale GJ/(rho Ip L²) retain their definitions. The radial load now depends
on the displaced radius r+s+w, with reference mass rho A dx.

Up to constants, the dimensionless rotating potential is

```
integral [chi/(2d)*(w'+d*q²/2)² + q²/2 + b*q⁴/4
          -chi*kappa/(2d)*(r+s+w)² + eta*sin²(theta)/2] ds.
```

The sectional strain approximation and prescribed-spin constraint remain
explicit assumptions. This adds neither exact finite-strain elasticity nor
a varying cross-sectional geometry/mass model. The centroid is constrained
to move radially. Symmetric centroidal section integration removes the
axial/torsional Coriolis cross terms in these two retained coordinates;
this says nothing about the omitted flap/lag coordinates.

Define normalized tension n=N/(EA) and torsional flux P. Stationarity gives

```
w' = n - d*q²/2,                  n' = -kappa*(r+s+w),
(1+chi*n)*q+b*q³ = P,            P' = eta*sin(2theta)/2,
w(0)=0, theta(0)=beta, n(1)=0, P(1)=0.
```

Reference-dead-load tension is recovered by suppressing w in the radial
force, not by setting axial mass to zero. Thus static load feedback and
retained axial inertia are separate changes. No inherited equilibrium is
silently reused as a solution of these new equations.

For axial perturbation v=delta w/sqrt(d) and torsion perturbation phi, the
same mass normalization as the parent gives

```
Energy = integral [chi*(v'+h*phi')² + k*phi'² + V*phi²
                   -chi*kappa*v²] ds,
h=sqrt(d)*q, k=1+chi*n+3b*q², V=eta*cos(2theta),
Mass = integral [v²+phi²] ds.
```

The negative axial tangent term is the second variation of the same
centrifugal potential used for static feedback. Adding static load feedback
without that term would give an inconsistent linearization. Its dimensionless
coefficient obeys chi*kappa*scale=Omega². The natural tip fluxes vanish;
the half-wave sine basis satisfies those conditions because q(1)=n(1)=0.

## A continuous fixed point and its error

For continuous candidates w,theta, form

```
n_w(s)=kappa*integral_s^1 [r+t+w(t)]dt,
P_theta(s)=-eta/2*integral_s^1 sin(2theta(t))dt,
z(s)=inverse[(1+chi*n_w)z+bz³=P_theta],
T_w(s)=integral_0^s [n_w-d*z²/2]dt,
T_theta(s)=beta+integral_0^s z dt.
```

Use the closed rectangle 0<=w<=W and |theta-beta|<=eta/4. With upper
parameter bounds throughout,

```
Q=eta/2, W=kappa*(r/2+1/3)/(1-kappa/2).
```

The registered check kappa_min*(r+1/2)-d*eta_max²/8>=0 ensures that T_w'
is nonnegative: n_w>=kappa_min*(r+(s+1)/2)*(1-s), whereas d*z²/2 is at
most d*eta_max²*(1-s)²/8. The upper W bound follows by dropping the
nonpositive twist shortening. The theta rectangle follows from
|z(s)|<=eta_max*(1-s)/2. Zero spin is handled exactly.

Strong monotonicity of the cubic law gives the componentwise Lipschitz matrix

```
Lww=kappa/2+d*chi*kappa*eta²/16, Lwtheta=d*eta²/6,
Lthetaw=chi*kappa*eta/6,          Lthetatheta=eta/2.
```

Both row sums are checked below one. The map has one fixed point in this
admitted rectangle. This does not assert global uniqueness outside it.
If residual upper bounds are rw,rt, the component errors are bounded by
(I-L)^(-1)*(rw,rt). The determinant and inverse sign conditions are checked
with outward scalar arithmetic. Physical parameters may occupy intervals;
the residual and contraction bounds apply uniformly to their admitted family.

Saved profiles are piecewise linear. The radial-load integral is evaluated
exactly on each candidate cell. The candidate sine integral uses endpoint
cosine differences and a constant-slope branch. A numerical inverse is only
a guess: its exact interval constitutive residual supplies its enclosure.

Let Mw,Mtheta bound the candidate slopes. Set

```
A1=chi*kappa*(r+1+W), A2=chi*kappa*(1+Mw),
Z1=eta/2+A1*Q,
Z2=eta*Mtheta+A2*Q+2*A1*Z1+6*b*Q*Z1².
```

Implicit differentiation bounds |z'| by Z1 and |z''| by Z2 within each
aligned cell. For T_w's integrand its second derivative is bounded by
F2=kappa*(1+Mw)+d*(Z1²+Q*Z2). Composite midpoint errors are F2/(24m²)
and Z2/(24m²). Continuous interpolation allowances are
[kappa*(r+1+W)+d*Q*Z1]*h²/8 and Z1*h²/8. Nodal residuals, quadrature and
interpolation bounds are added before applying the inverse contraction matrix.
No smoothness across candidate breakpoints is assumed. Exact constant-angle
states use Q=Z1=Z2=0, not numerical sine roundoff.

At zero torsional gradient, the independent axial solution is analytic. For
x=sqrt(kappa),

```
w(1)=r*(sec(x)-1)+tan(x)/x-1,
n(0)=sec(x)-1+r*x*tan(x).
```

The zero-spin limits are zero. Directed trigonometric intervals verify
inclusion of these endpoints in the generic continuous residual bounds.
An independent RK4 initial-flux shooting solve uses a bracketed cubic inverse
and two terminal traction residuals for the nonlinear states. It is a numerical
control, with no assigned independent physical accuracy.

## Positivity, spectra and static screens

Young's inequality and mixed-boundary Poincare give a continuum first
eigenvalue lower bound equal to the minimum of

```
chi*(pi²/8-kappa), (1-chi*d*Q²)*pi²/4-eta.
```

Both are required positive. A one-sine pure-torsion trial gives the broad
upper bound [1+chi*n_max+3bQ²+chi*dQ²]*pi²/4+eta. These bounds establish
positivity and a broad first-frequency enclosure, not a resolved continuous
frequency change against the parent. In particular the parent's massless
local scalar operator is not the new quasistatic limit: eliminating axial
strain with its negative spin potential produces a nonlocal Schur operator.

Nested sine spaces of orders 4,8,12 per field retain that negative term and
the updated static coefficients. Simpson/block construction is compared with
Gauss integration of the unexpanded Hessian square. The latter independently
uses Gauss sine integration and bracketed cubic inversion. Four full roots
and one finite massless-axial Schur root per matrix are enclosed by exact
integer indexed inertia. These indices apply only to the serialized matrices;
quadrature, background and spatial errors remain outside those certificates.
Signed first-frequency ratios against the parent's corresponding finite
matrix keep unresolved changes. At zero spin,the continuum operator is
identical to the parent's and chi>1 puts its first axial mode above the
torsional root pi²/4. Both finite enclosures must contain that analytic root.
Different quadrature roundoff is retained in the finite ratio interval;
literal matrix equality is not required. Finite resolved shifts are not
resolved continuum measurements.

Fiber strain remains epsilon=n+(r_section²-Ip/A)*q²/(2L²). Because
0<=r_section²<=3Ip/A, a global upper is n(0)+dQ² and the root corner supplies
the lower witness n(0). The inherited authored 0.005 screen is evaluated
again for the new states. It is not a material allowable, dynamic-amplitude
bound or operating admission; earlier failures stay immutable regardless
of the new classifications. Tip mean extension cannot replace peak strain.

All 36 source conditions, E/density, authored isotropic nu values and prior
results were exposed. The derivation, section and shared directed arithmetic
remain trusted; no formal proof checker is used. There is no new measurement,
fit, holdout, material identification, qualified strength/fatigue, forced
response, damping, warping inertia/restraint, flap/lag/aeroelastic coupling,
full rotor stability or flight/control authority. AE-05 receives no new
stress-history or fatigue calibration.

