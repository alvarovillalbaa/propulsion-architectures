# Homogeneous transient energy in the fixed-spin Kelvin beam

Retain the [source continuum](../bending-dynamics-v1/derivation.md) and
[Kelvin constitutive choice](../kelvin-bending-v1/reference.md). On the
clamped-root H2 form space V, M is the positive mass form,
K=K0+Omega^2 G is elastic plus conservative centrifugal stiffness, and
C=alpha M+tau K0 is the nonnegative viscous form. Spin, alpha and tau are
constant in time. Free-tip and interface conditions are variational.

The primary context [Paunonen and Phan](https://arxiv.org/pdf/2104.08025),
page 1 equation (1), uses Euler-Bernoulli bending viscosity plus velocity
damping and prescribed initial displacement/velocity. Its first two pages
were inspected for this model context. Its clamped-clamped geometry,
weighted Galerkin controller, coefficients and tracking results are not
imported. The estimates below are derived here for the retained source forms.
The failed HTML retrieval is recorded in the development evidence; the PDF
text retrieval succeeded. No source body was copied into this repository.

## Energy identities without shared modes

For M u_tt+C u_t+K u=0 write v=u_t and

    E=(M(v,v)+K(u,u))/2,
    X=Re M(u,v)+C(u,u)/2.

Real parts cover complex states; real states are included. Testing by v gives
E'=-C(v,v). Differentiating X and testing the equation by u gives

    X'=M(v,v)-K(u,u).

The C(u,v) terms cancel exactly. K and C need not commute or share
eigenfunctions. In particular centrifugal stiffness is never inserted into
the material viscosity. E is total transient mechanical energy, not the
displacement energy norm, old phasor-error norm or energy of the forced
particular solution.

The identities first hold on the classical generator domain. They extend
as inequalities to finite-energy solutions in V x H by dissipative energy
closure. This closure is available for the positive bounded piecewise forms:
C is continuous on V, nonnegative, and K is coercive there. For the first-order
generator A(u,v)=(v,-M^-1(Ku+Cv)), its dissipativity is the first identity.
For positive s, solving (s-A)(u,v)=(f,g) reduces to the coercive variational
problem (s^2 M+s C+K)u=M g+s M f+C f. Lax-Milgram gives the resolvent;
the densely defined energy realization generates the contraction evolution.
Equivalently Galerkin approximations obey these dimension-independent estimates
and their energy limits inherit them. This argument concerns the written
linear model, not material regularity, measured damping or a formal proof
assistant certification.

## Uniform constants for a parameter rectangle

The unchanged source bounds supply K>=L M, K0>=L0 M and
K0>=(1-eta) K, with L,L0>0 and 0<=eta<1. Also K0<=K. Therefore

    beta=max(L0,(1-eta)*L),
    d=alpha_min+tau_min*beta,
    c=alpha_max/L+tau_max

give C>=d M and C<=c K for every constant alpha,tau pair in the rectangle.
The bounds are form bounds on the whole continuum, not modewise assigned
damping rates. The direct zero-spin L0 bound can improve the relative-form
bound at spin. Its use does not replace the source first-eigenvalue bounds.

Take any rational l with 0<l<=sqrt(L), and choose

    epsilon=theta*min(d,l),  0<theta<=1/2,
    a=1-epsilon/l, U=1+epsilon/l+epsilon*c.

Cauchy and 2ab<=a^2+b^2 give |M(u,v)|<=E/sqrt(L)<=E/l;
the positive term C(u,u)/2 is at most c E. Thus

    a E <= F=E+epsilon X <= U E,  a>=1/2.

Since d>=2epsilon, the differentiated identities give

    F'<=-(d-epsilon)M(v,v)-epsilon K(u,u)
       <=-2epsilon E <=-(2epsilon/U)F.

Integration yields

    E(t)<=P exp(-r t)E(0), P=U/a, r=2epsilon/U.

The physical energy identity also gives E(t)<=E(0). This is uniform over
all finite-energy initial states and all constant pairs in the rectangle.
It imposes no finite spectral cutoff and no smallness condition on spin
beyond the retained fixed-spin model. Zero initial energy remains zero.

## Exact rational sufficient horizons

The protocol fixes theta in {1/8,1/4,1/2} and targets 2^-n for n=1,10,20.
For each theta let k be the smallest nonnegative integer with P<=2^k.
Set m=k+n and T=m/r. All values are exact rational numbers after the
outward 80-bit source-root enclosure. Since exp(1)>1+1=2, for every real
t>=T and every nonzero initial energy,

    E(t)/E(0)<=P exp(-r t)<=P exp(-m)<P*2^-m<=2^-n.

The code selects the smallest sufficient T among the three registered
choices, using their declared order to resolve ties. It does not optimize
over every Lyapunov function, solve an exact semigroup norm or identify the
first time the actual energy reaches a target. Model seconds derive from
the source's authored SI coefficients; they are not calibrated rotor times.
An energy target 2^-20 is not a displacement-amplitude target 2^-20.

If d=0, positivity of beta implies alpha_min=tau_min=0. The closed rectangle
therefore contains the exactly undamped member. Its nonzero initial energy
is conserved, refuting any uniform target below one at any finite horizon.
This is neither instability nor failure of every positive-damping member.

## What transfers to an identically forced problem

The difference between two solutions with the same force, fixed spin and
the same actual alpha,tau pair satisfies the homogeneous equation. Its
initial difference energy obeys this bound. This includes comparison with
a periodic particular solution if such a solution and finite initial
difference energy are supplied separately. The current study supplies neither
that initial difference nor a normalized forced-response error budget.
It therefore leaves actual forcing onset, pointwise stress, fatigue,
relative phasor-error timing, spinup and physical rotor qualification open.

## Numerical independence and applicability

The primary uses integer square root and exact rational coefficients. The
separate reader uses 112-bit integer bisection to check the 80-bit enclosure,
reintegrates centrifugal bounds with exact Simpson/Fubini cubics, and rebuilds
every Lyapunov coefficient and candidate/view horizon. It does not import
the primary kernel, source or study. Source data, Fraction, strict record I/O
and this written argument remain shared. Arithmetic agreement does not replace
independent human mathematical review or physical validation. All source
domain exclusions and earlier steady/onset outcomes remain unchanged.
