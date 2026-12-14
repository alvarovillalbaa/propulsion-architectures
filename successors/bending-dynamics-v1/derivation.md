# A first dynamic boundary for the fixed radial beam

The [static parent](../graded-rotating-v1/derivation.md) fixes positive piecewise
rigidity B=EI and line mass mu on x in[0,L], with root radius r0>=0. Retain its
unextended centrifugal coefficient `T(x)=integral_x^L mu(s)(r0+s)ds`. Add only
distributed transverse kinetic energy. For infinitesimal uncoupled flap motion
at constant spin, the forms are

```text
m(u,v) = integral mu*u*v,
aOmega(u,v) = integral [B*u''*v'' + Omega²*T*u'*v'].
```

Functions are H2 with u(0)=u'(0)=0. Free-tip and interface conditions are
natural variational conditions. Positive bounded piecewise coefficients give a
positive self-adjoint operator with discrete spectrum in the mass inner product.
This extends the static mechanics; it does not infer a rotor's damping, initial
state, aerodynamic feedback, in-plane/Coriolis coupling, rotary inertia or shear.
The uncoupled flap scope is consistent with the separate flap/lead-lag equations
in [NASA TM X-62299](https://ntrs.nasa.gov/api/citations/19780025346/downloads/19780025346.pdf),
printed pages2-3. Its approximations are not used as numerical truth here.

## A continuum lower bound, including rotation

Write u(x)=integral_0^x(x-s)u''(s)ds. Weighted Cauchy and integration against
mu(x) give `m(u,u)<=D*a0(u,u)`, where

```text
D = integral_0^L mu(x) integral_0^x (x-s)²/B(s) ds dx > 0.
```

For uniform B and mu, D=mu*L⁴/(12B). It is a compliance-trace bound, not an
exact first eigenvalue. On a piecewise card it is integrated without quadrature
by the primary; the audit integrates the compliance diagonal another way.

Since T'=-mu(r0+x), completing a square and integrating by parts gives

```text
integral T*u'²
  = integral T*(u'-u/x)² + integral mu*(1+r0/x)*u²
  >= (1+r0/L)*m(u,u).
```

T is continuous across interfaces and T(L)=0. The root boundary term vanishes:
clamping gives u(x)=O(x^(3/2)) from Cauchy, so T*u²/x tends to zero. A density
argument supplies the identity for every admitted H2 function. Thus

```text
lambda1(Omega) >= 1/D + Omega²*(1+r0/L) > Omega².
```

Consequently synchronous one-per-revolution forcing is below the first mode in
this written flap model. This excludes a first-mode pole there; it does not
establish small response, general rotor stability, absence of resonance in
another direction, fatigue safety or physical applicability.

## A continuum upper bound from a finite space

Use nested spans of (x/L)^j,j=2..3,2..5,2..7. They satisfy the essential root
conditions. Their exact stiffness/centrifugal/mass matrices define finite
generalized Ritz eigenvalues. The min-max principle puts each finite first
eigenvalue above the continuum first eigenvalue. Forward LDLpositive-definiteness
bisection encloses the finite root, and its upper endpoint is a continuum upper
bound. Its lower endpoint is **not** a continuum lower bound. Reverse elimination
and exact interpolatory quadrature independently check the numerical bracket.
All nested upper endpoints must decrease; a larger space does not make the
compliance lower bound sharp. No fitted Southwell coefficient is introduced.

## What a quasi-static error certificate means

Let the harmonic particular response solve `(K-nu²M)u_nu=f` and static equilibrium
solve `K*u0=f`, for the same spatial force. Below the first mode, expansion in
mass-orthonormal modes gives the modal multiplier

```text
(u_nu-u0)_j / (u0)_j = nu²/(lambda_j-nu²).
```

In the Kenergy norm its operator norm over all nonzero spatial forces is
exactly `nu²/(lambda1-nu²)`, attained by first-mode forcing. If Lb<=lambda1<=Ub
and nu²<Lb, this norm lies between `nu²/(Ub-nu²)` and `nu²/(Lb-nu²)`. An upper
bound below an authored budget certifies every spatial load in this model.
A lower bound above the budget refutes that **uniform** assertion: some spatial
load fails. It does not say every load fails, identify an old aerodynamic load's
actual error or supply a displacement/stress/fatigue tolerance. No initial
transient or damping is certified. Outside proven below-first-mode separation,
this stage retains unavailable/unresolved labels rather than extending the formula.

## Published numerical comparison and provenance

[NASA-CR-189212](https://ntrs.nasa.gov/citations/19930005610), Table4 on printed
page11, compares analytic and SAPNEWnumerical frequencies; it is not an
experimental frequency dataset. The [normalized tokens](source-table.json)
retain all three printed modes. Only the first is compared here, using exact
printed E,I,m,L and a separately authored zero-offset interpretation. The
selected table does not explicitly state root offset. Its rounded inertia is
not replaced by a rectangle calculation or adjusted to match a frequency.
Closed0.005Hz half-digit intervals are merely printing sensitivities. Overlap
does not reproduce hidden original inputs; disjointness remains recorded.
Official metadata/PDF text were read; screenshot acquisition failed and binary
body/independent transcription/rights review remain unverified. Source tokens,
arithmetic library, conversion and the written model remain shared.
