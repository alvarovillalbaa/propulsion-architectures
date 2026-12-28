# A common energy bound under arbitrary damping variation

Retain the [fixed-spin continuum](../transient-energy-v1/reference.md):
M is the positive mass form, K=K0+Omega^2 G is coercive elastic/centrifugal
stiffness on the clamped-root H2 form space, and all geometry, M, K0 and spin
remain fixed. Replace the constant damping pair with bounded measurable
alpha(t),tau(t) in the same closed source rectangle, with

    M u_tt+C(t)u_t+K u=0, C(t)=alpha(t)M+tau(t)K0.

No derivative, dwell time, monotonicity or statistical law for the two histories
is imposed. This includes abrupt switching. It is an authored constitutive
sensitivity, not temperature-dependent material identification or spinup.

The Kelvin-Voigt/velocity-damping context was rechecked in
[Paunonen and Phan, equation (1), page 1](https://arxiv.org/pdf/2104.08025).
Their coefficients are constant and their geometry is clamped at both ends;
their controller and results are not imported as a time-varying beam theorem.
The common-form estimate below is derived here. No empirical body is copied.

## Use a fixed reference damping form

Let Cmin=alpha_min M+tau_min K0 and D(t)=C(t)-Cmin>=0. The accepted coercivity
constants K>=L M, K0>=L0 M and K0>=(1-eta)K give

    beta=max(L0,(1-eta)L), d=alpha_min+tau_min beta,
    cref=alpha_min/L+tau_min,
    h=(alpha_max-alpha_min)/L+(tau_max-tau_min).

Thus C(t)>=d M, Cmin<=cref K and D(t)<=h K. Define zeta as the maximum of
(alpha_max-alpha_min)/alpha_max and (tau_max-tau_min)/tau_max, assigning zero
to a component whose maximum is zero. Then 0<=zeta<=1 and D(t)<=zeta C(t).
Indeed each lower coefficient is at least (1-zeta) times any admitted actual
coefficient. The positive-form Cauchy inequality, without any commutation,
therefore gives, with q=zeta*h,

    |D(t)(u,v)|^2 <= q K(u,u) C(t)(v,v).

For v=u_t put

    E=[M(v,v)+K(u,u)]/2,
    Xref=Re M(u,v)+Cmin(u,u)/2, F=E+epsilon Xref.

The reference is fixed in time. The equation gives almost everywhere

    E'=-C(t)(v,v),
    Xref'=M(v,v)-K(u,u)-Re D(t)(u,v).

No C'(t) appears. Substituting C(t) into the old constant-parameter cross
functional would instead introduce that derivative or jumps in the functional;
the old proof alone does not certify the new history class.

For any positive l<=sqrt(L), Cauchy gives |M(u,v)|<=E/l. Consequently

    a E<=F<=U E,
    a=1-epsilon/l, U=1+epsilon/l+epsilon*cref.

## A scalar quadratic form bounds all continuum states

Suppose d>0. Write y^2=C(t)(v,v), z^2=K(u,u). The derivative satisfies

    -F'>=(1-epsilon/d)y^2+epsilon*z^2-epsilon*sqrt(q)*y*z.

Set xi=y/sqrt(d), so 2E<=xi^2+z^2. The smaller eigenvalue of this scalar
two-form quadratic bound is half of

    mu=d-sqrt(R), R=(d-2epsilon)^2+epsilon^2*d*q.

This is a two-variable algebraic bound, not a beam eigenmode approximation.
Choose any of the three old theta values in (0,1/2] and

    epsilon=theta*min(l,4d/(4+dq)).

Then epsilon<=d/2, a>=1/2 and

    N=d^2-R=4d*epsilon-(4+dq)*epsilon^2>0.

For numerical stability evaluate mu=N/[d+sqrt(R)]. An outward root upper
therefore gives a strictly positive rational mulow without subtracting two
nearly equal numbers. It also certifies the exact rational inequalities

    A=d-epsilon-mulow/2>=0, B=epsilon-mulow/2>=0,
    A*B-epsilon^2*d*q/4>=0.

Hence -F'>=mulow E>=(mulow/U)F, and for every admitted history

    E(t)<=min(1,P exp(-r*t))*E(0), P=U/a, r=mulow/U.

All constants are common to the entire rectangle and all initial energy states.
At zero rectangle width, q=0, sqrt(R)=d-2epsilon and mu=2epsilon exactly;
epsilon, a,U,P,r and the three candidate horizons recover the old constant-
parameter formula. This limiting identity is exercised by authored controls;
the positive source rectangles themselves have nonzero widths.

## Measurable histories and finite-energy closure

The identities hold first for spatial Galerkin systems. Their finite-dimensional
equations with bounded measurable coefficients have absolutely continuous states,
so the fixed-reference energy identity holds almost everywhere even across
coefficient jumps. Estimates above are independent of the Galerkin dimension.
The integrated dissipation bound controls sqrt(tau(t))*K0^(1/2)v and the
mass velocity; bounded histories and u in the fixed form space permit the
weighted damping term in the weak equation. Weak compactness and the energy
closure give finite-energy limits with the same integrated inequality. The
linear difference estimate gives uniqueness in this energy-closure class;
weak time continuity and lower semicontinuity extend the bound from almost
every time to every time. No derivative of a history or uniform modal cutoff
is used. The initial energy may be arbitrary finite and is not physically fitted.

In the registered source cohort the material-viscosity cards either have
tau identically zero or a strictly positive tau_min. The first case has only
bounded time-dependent mass damping; the second uniformly controls the form
velocity through viscous dissipation. Thus the source study does not require
an existence assertion for intermittently degenerate bending viscosity.

If d=0, the rectangle contains the identically undamped history. It conserves
every nonzero homogeneous initial energy. Thus no uniform horizon for a
strictly smaller energy fraction can hold over all admitted histories. This
does not assert that every other history fails or that the beam is unstable.

## Complete targets and proof boundaries

For each source energy target 2^-n, choose the least integer k>=0 with P<=2^k
and set T=(k+n)/r. Since exp(1)>2, every real t>=T has E(t)/E(0)<2^-n for
positive E(0). Zero initial energy stays zero. Select the least of the three
candidate sufficient horizons with source-order tie breaking. These are
sufficient energy-fraction times, not amplitude/phasor-error budgets or
minimum physical settling times. No time discretization or simulation of a
selected history replaces the whole-history inequality.

The secondary uses 112-bit binary roots versus integer square roots for the
80-bit report enclosures, the expanded discriminant versus the sum of squares,
the equivalent determinant polynomial, and doubling search for the binary
prefactor ceiling. All 204 families, 561 witnesses, 1,683 candidate targets
and 936 view-target joins are rebuilt. Source geometry/spectral constants,
source data, Fraction, I/O, pure scalar root caches and this written proof
are shared premises. Source bounds are reopened, not newly fitted or solved.
There is no formal proof checker or independent human mathematical review.

All old steady, onset, source-domain and benchmark results remain in their
original constant-parameter scope. There is no fixed periodic phasor to which
those guarantees automatically transfer under arbitrary coefficient histories.
No varying spin/stiffness, aerodynamic feedback, thermoelastic coupling,
pointwise stress, fatigue, physical material damping, hardware/consumer
admission or rotor qualification is inferred. No new measurement, empirical
source body, environment, publication or recovered-laptop merge is supplied.
