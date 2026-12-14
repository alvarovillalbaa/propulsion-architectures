# Certified numerical rotating extrema by ordered step potentials

This stage evaluates the endpoint values left open by the
[convex-influence theorem](../spin-load-order-v1/derivation.md). Geometry,
material reference tokens, dead loads, body load and all 40 source load classes
remain fixed. It adds no physical blade or material calibration.

For the unit tip influence w, let u=w'. The mixed problem is
-(EI*u')'+N*u=1, u(0)=0,(EI*u')(L)=0. The prior positive-inverse comparison
continues to hold for bounded nonnegative step potentials: testing a difference
with its negative part requires neither N derivatives nor continuity. With
N_lower<=N_true<=N_upper, it gives

```text
u_upper_potential <= u_true <= u_lower_potential
w_upper_potential <= w_true <= w_lower_potential.
```

On each section N_true is a continuous decreasing quadratic. Its endpoint
values therefore provide exact lower/upper constants on every layer. Uniform
16,32,64 subdivisions per original section give nested potential envelopes.
The true continuous centrifugal influence remains convex by the parent's
theorem, so its minimum/maximum load forms are already known. Evaluate each
fixed extremizing load, plus the unchanged body load, against the two step
influences to enclose each sharp endpoint. A step potential is a comparison
operator; no claim that its own optimal load forms equal those of the continuous
source is needed. Uncapped atoms still represent unattained ordinary-density
limits, not a newly admitted physical point load.

## Exact layer condensation

On a layer of length h and constant EI,N, put v=N*h²/EI. Define
C=sum v^k/(2k)!, S=sum v^k/(2k+1)!, F=sum v^k/(2k+2)!. These are positive entire
series. In hyperbolic notation C=cosh(sqrt(v)), S=sinh(sqrt(v))/sqrt(v), but
neither a library square root nor exponential is used.

For endpoint slopes u_a,u_b, the outward fluxes satisfy

```text
[-m_a,m_b] = [[A,-B],[-B,A]]*[u_a,u_b] - [f,f]
A=(EI/h)*C/S; B=(EI/h)/S; f=h*F/S.
```

For N=0, A=B=EI/h and f=h/2 exactly. The identities follow by solving the
constant-coefficient slope equation with particular solution 1/N; equivalently
A-B=N*f. Summing layer fluxes imposes interface continuity. Root u=0 is removed
and the free-tip equation has zero outward flux. Positive bending and N>=0 make
the assembled mixed operator coercive; its tridiagonal matrix is an irreducible
M-matrix. Interval elimination requires every Schur pivot lower bound to be
strictly positive and refuses otherwise. Primary and audit eliminate in opposite
directions from separately constructed grids.

Each positive series retains 64 terms. The next term bounds the first omitted
term; all later term ratios are at most v/((2*65+d-1)*(2*65+d)) for factorial
offset d. When that ratio is below one, a geometric sum encloses the tail. Every
operation uses private directed Decimal100 contexts. No library transcendental
rounding assumption is involved. Directed arithmetic and these analytic
primitives are shared by the two numerical implementations; this is explicitly
not independent arithmetic software or a formal proof checker.

## Continuous integration of the enclosed unit influence

For N>0 write T(t)=sinh(sqrt(N/EI)*t)/sqrt(N/EI), using its positive series.
Inside a layer,

```text
u(t)=(u_a-1/N)*T(h-t)/T(h)+(u_b-1/N)*T(t)/T(h)+1/N.
```

For N=0, u(t)=u_a+(u_b-u_a)t/h+t(h-t)/(2EI). Integrals of t^j*T(t), j=0,1,2,
use positive series and exact rational endpoints. For a truncated integral its
omitted terms are bounded by the integral over the full normalized unit layer;
the same geometric ratio gives a valid tail. T(h-t) moments follow by substitution
and the degree-two binomial expansion, retaining signed interval arithmetic.

Prefix integrals of u,x*u,x²*u yield w and every piecewise affine load functional.
For q(x)=p+d*x on [a,b], integration by parts gives

```text
integral_a^b w*q = [(p*x+d*x²/2)*w]_a^b
                  -p*integral_a^b x*u -(d/2)*integral_a^b x²*u.
```

No node sampling or numerical quadrature supplies a continuum-error claim.
Layer interval errors and potential-envelope errors are included. Mesh
differences remain diagnostics; comparison theory, rather than extrapolated
convergence order, supplies the bounds.

## Retention and verification

All eight source cases and five cap classes run at 0,1500,3000RPM. Zero speed
uses the exact rational parent analytic model. Both nonzero speeds retain
16,32,64 refinements: 280 score rows, with 120 final case/cap/speed views. Exact
operator equality allows five operator cards to share influences across source
load cases, yielding 30 distinct pairs/60 step BVPs. This saves repeated
arithmetic without merging case loads or inventing independent specimens.

Nonzero-speed bounds are rounded outward on a 1e-12m grid and padded by one
additional grid unit. The separately assembled/reverse-eliminated bounds must
lie inside these published bounds. The 1% relative-width screen is a numerical
resolution target, not physical uncertainty or feasibility; unresolved widths
remain. Full node intervals and layer parameters are retained in a bounded
canonical compressed tape. The audit also checks source-derived cell tension,
node overlap, flux residual inclusion, independent cap feasibility, nesting and
the exact zero-speed endpoint values.

The old NASA uniform/triangular 50N continuum references provide fourteen
additional checks: each exact zero-speed value lies in its old interval, and
each nonzero-speed step bracket contains the old tip interval at every mesh.
Source profiles are normalized to exactly50N, explicitly preserving the earlier
decimal-rendering deviation. The inherited finite pi token defines the same
numerical model; it is not an RPM uncertainty interval. Old references are
reused, not new observations or independently sourced measurements.

These enclosures qualify only the stated fixed-geometry static operator.
Three old outside-domain source cases remain. Newly varied extreme shapes are
not certified physically small-deformation. No actual aerodynamic density cap,
material allowable, uncertainty coverage, installed rotor, dynamic stability,
fatigue or aircraft conclusion follows.
