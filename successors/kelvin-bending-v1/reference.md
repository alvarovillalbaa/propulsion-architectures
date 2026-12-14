# Bending viscosity in a spinning continuum beam

This successor retains the [source forms](../bending-dynamics-v1/derivation.md)
M, K0 and G, with K=K0+Omega^2 G. The new damping form is

    C(u,v)=alpha*M(u,v)+tau*integral B*u''*conj(v''),

where alpha>=0 has units 1/s and tau>=0 has units s. The viscous bending
moment is tau*B*u_xxt. The same common ratio tau applies on every piecewise
section. Centrifugal geometric stiffness is conservative; it is not multiplied
by a material viscosity in this constitutive choice. At nonzero spin K0 and
K need not share modes. We do not insert alpha+tau*lambda_j as the actual
material damping rate of each spinning mode.

[Paunonen and Phan](https://arxiv.org/pdf/2104.08025), page 1, equation (1),
provides primary context for an Euler-Bernoulli beam with both a viscous bending
moment and velocity damping. Only that model paragraph was inspected here;
its clamped-clamped geometry, controller, coefficients and results are not
imported. The [MOOSE Rayleigh documentation](https://mooseframework.inl.gov/releases/moose/2021-05-18/modules/tensor_mechanics/Dynamics.html)
describes mass/stiffness proportional damping; its Rayleigh section was read
as HTML, without inspection of embedded equation images. Our formulas below
are derived here. No external material value is imported.

## Relative centrifugal form

For clamped H2 functions, weighted Cauchy gives

    |u'(x)|^2 <= [integral_0^x 1/B(s) ds] * K0(u,u).
    G(u,u) <= Dg*K0(u,u),
    Dg = integral_0^L T(x)*integral_0^x 1/B(s) ds dx.

Dg has units s^2. For z=Omega^2*Dg, set eta=z/(1+z)<1. In the K Hilbert
space let A represent M and N represent Omega^2 G. Then 0<=N<=eta I,
K0 is represented by I-N, and ||A||<=1/Lb for a source first eigenvalue
lower bound Lb. Both A and N are compact, by compact embeddings of H2 into
L2 and H1 on a finite interval. Positive bounded piecewise source coefficients
and the clamped root ensure the required norm equivalence. The audit uses
the Fubini identity Dg=integral mu(y)(r0+y)*integral_0^y (y-s)/B(s) ds dy.
Both integrands are piecewise cubic and integrated exactly.

## Auxiliary Rayleigh operator and a material defect

For frequency nu>=0 put t=nu^2. The material normalized phasor operator is

    H_K=I-t*A+i*nu*(alpha*A+tau*(I-N)).

The comparison H_R replaces I-N by I; its damping is alpha M+tau K.
These are distinct models at nonzero spin. In the source spectral basis its
squared static-relative-error multiplier is

    F(lambda,t,alpha,tau) =
      [t^2+t*(alpha+tau*lambda)^2] /
      [(lambda-t)^2+t*(alpha+tau*lambda)^2].

For lambda>t, differentiation gives

    dF/dlambda = -2t*[(t*tau^2+alpha*tau)*lambda^2
                       +(alpha^2+t)*(lambda-t)] / denominator^2.

It is strictly negative when t>0. Hence the Rayleigh operator error norm
is sqrt(F(lambda1,...)). At fixed lambda the sign of the derivative in
(alpha+tau*lambda)^2 is lambda*(lambda-2t). Its extrema on a nonnegative
parameter rectangle occur at the lower/lower or upper/upper corner.
Each corner function decreases with lambda; their min and max do too.
Source first-eigenvalue endpoints therefore enclose both rectangle extrema.

For t<Lb let d=1-t/Lb>0. Real coercivity gives ||H_K^-1||<=1/d.
The spectral comparison gives ||H_R^-1||<=1/sqrt(d^2+t*tau^2).
The resolvent identity, with ||N||<=eta, gives

    ||H_K^-1-H_R^-1|| <=
      sqrt(t)*tau*eta / [d*sqrt(d^2+t*tau^2)] = Delta(tau).

This increases with tau, so Delta(tau_max) applies over the full rectangle.
Norm differences of the two error operators are at most Delta. Expand each
reference best/worst norm interval by this amount, clip a negative lower
endpoint to zero, then square. Roots are rounded outward on a 2^-80 grid.
The independent reader uses binary search at 112 bits and checks containment,
not identical rounding. Zero defect retains exact rational source intervals.
At zero spin, N=0 and the reference equals the Kelvin model exactly. At
zero tau the complete old mass-damping model is recovered exactly.

## An infinite-mode floor and an all-frequency extension

If nu*tau>0 then Im H_K>=nu*tau*(1-eta) I, so H_K is invertible without
knowing which higher eigenvalue is near nu^2. The adjoint has the corresponding
opposite coercivity; closed range and trivial adjoint kernel give surjectivity.
Its error norm is at most 1+1/[nu*tau*(1-eta)]. This bound can be very loose.
Inherited separation labels are recorded separately and never reclassified.
The tau=0 family retains the source separation boundary.

Because A,N are compact, H_K=(1+i*nu*tau)I+compact. Its inverse minus I is

    [-i*nu*tau/(1+i*nu*tau)] I + compact.

The essential norm is nu*tau/sqrt(1+t*tau^2), a lower bound on the error
operator norm. This can refute an all-load budget even beyond first-mode
separation. It says some spatial loads approach or exceed that floor;
it is not a lower error bound for every load. It is specific to the infinite
Euler-Bernoulli model. Shear, rotary inertia, material dispersion and actual
forcing bandwidth may change its physical relevance.

All quantities describe steady phasors for a fixed spin and common constant
parameters. No onset, finite-window, material calibration, physical stability,
aircraft qualification or downstream operating authority transfers.
