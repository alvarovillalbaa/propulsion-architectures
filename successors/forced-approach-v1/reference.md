# From rest to a periodic and quasi-static amplitude bound

Retain the [Kelvin forms](../kelvin-bending-v1/reference.md) and
[whole-space energy theorem](../transient-energy-v1/reference.md). The new
initial-value problem is M u_tt+C u_t+K u=f cos(nu*t+phi), t>=0, with
incremental u(0)=u_t(0)=0. It covers every common real phase phi and every
nonzero real spatial force f. K=K0+Omega^2 G, C=alpha M+tau K0 and all
parameters are constant in time. This is force onset at fixed spin, not spinup.

[MIT driven-oscillator notes, section 2](https://ocw.mit.edu/courses/res-8-009-introduction-to-oscillations-and-waves-summer-2017/mitres_8_009su17_lec5.pdf),
PDF pages 2-3, distinguish a particular solution from the complementary
solution needed for rest initial data. That portion was read as oscillator
context; its scalar example supplies no rotor coefficients or the continuum
estimates derived below. No empirical source body is imported.

## A noncommuting phasor bound at every frequency

Normalize the phasor operator on the K Hilbert space:

    H=I-s A+i nu (alpha A+tau (I-N)), s=nu^2,
    A=K^-1/2 M K^-1/2, N=K^-1/2 Omega^2 G K^-1/2.

Here 0<=A<=I/L, 0<=N<=eta I and kappa=1-eta>0. For any complex state h
put a=<A h,h>/||h||^2 in [0,1/L]. With the lower endpoints alpha0,tau0,

    |<Hh,h>|^2 / ||h||^4 >=
    D(a)=(1-s a)^2+s(alpha0*a+tau0*kappa)^2.

The real part is exactly 1-s a and the nonnegative imaginary part is bounded
below by nu(alpha0*a+tau0*kappa). Squaring therefore preserves the inequality.
Neither A nor N has to commute with the other. At s=0, H=I and min D=1.
At s>0 D is a strictly convex quadratic, with unconstrained minimizer

    a*=(1-alpha0*tau0*kappa)/(s+alpha0^2).

Clamp it to [0,1/L] and evaluate D exactly. The independent reader chooses
the endpoint or interior from derivative signs and uses the sum-of-squares
form instead of the primary expanded polynomial. This certifies the whole
interval, not a sampled minimum or an assigned modal damping rate.

If Dmin>0, Cauchy gives ||Hh||>=sqrt(Dmin)||h||. The adjoint obeys the same
modulus bound, so H has closed range and its range is dense by the trivial
adjoint kernel. It is therefore invertible, with ||H^-1||^2<=1/Dmin. The
bounded operator realization uses the same form space as the source. At
Dmin=0 this proof supplies no resolvent bound; it does not identify a pole.
Positive alpha0 or tau0 makes Dmin>0 at positive frequency. At alpha0=tau0=0
it remains positive below L and becomes zero when the allowed interval
contains 1/s. No earlier source separation label is rewritten.

## Initial difference energy for every common phase

Let u0=K^-1 f, and let h=H^-1 u0 denote the periodic displacement phasor
in the physical form coordinates. The particular solution is
u_p(t)=Re(exp(i(nu*t+phi))*h). The difference z=u-u_p is homogeneous, with

    z(0)=-Re(exp(i phi)*h),
    z_t(0)=nu Im(exp(i phi)*h).

Write h_phi=a+i b. Then

    2E_z(0)=||a||K^2+s||b||M^2
           <=max(1,s/L)(||a||K^2+||b||K^2)
           <=B2||u0||K^2, B2=max(1,s/L)/Dmin.

This is a sufficient bound for every phase, not the exact phase optimum.
The static amplitude ||u0||K is fixed and nonzero. No division by the
instantaneous sine/cosine signal occurs. At nu=0 the all-phase problem
includes a constant step f cos(phi); the old sine-only zero-frequency
relative RMS stays undefined and unchanged.

## Factored exact all-future horizons

For each of the three accepted source Lyapunov witnesses, the homogeneous
energy theorem gives

    ||z(t)||K^2/||u0||K^2 <= B2*min(1,P exp(-r t)).

If B2<=delta^2, time zero already certifies the amplitude tolerance delta.
Otherwise, with a positive uniform energy rate, choose the smallest integer
m>=0 such that P B2/delta^2<=2^m. Here the ratio exceeds one, so m>=1.
Set T=m/r. Since exp(1)>2, for every real t>=T,

    B2 P exp(-r t)<B2 P 2^-m<=delta^2.

Store all three integer exponents and the index selecting the least m/r,
breaking ties by the source witness order. Rates and prefactors remain in
the pinned parent. Their exact rational reconstruction is part of every
readback; this factorization avoids duplicating large denominators. The
finite T is sufficient, not an actual first-entry or optimal settling time.
No exponential evaluation, logarithm rounding, time grid or finite-mode
simulation enters the certificate.

## Transfer of a strict steady margin

The old steady report supplies a squared complex K-norm error upper. Round
its nonnegative square root upward on the 80-bit grid to Splus. For every
phase and time, ||u_p-u0 cos(nu*t+phi)||K<=Splus ||u0||K. If the authored
amplitude budget b has delta=b-Splus>0, triangle gives

    ||u-u0 cos(nu*t+phi)||K/||u0||K<=b, for every t>=T(delta).

Equality, absence or a negative margin receives no new quasi-static timing
certificate. Likewise a missing uniform energy or resolvent bound remains
a method absence. Source phasor refutations are not silently translated into
pointwise, all-future failures for a restricted real/common-phase force.
The old zero-sine RMS, domains, source patterns and outcomes remain distinct.

All bounds concern the same infinite linear beam and arbitrary spatial
forces. Actual aerodynamic loading, pointwise stress, fatigue, physical
material loss, spinup, gyroelastic coupling and rotor qualification remain
open. Arithmetic reconstruction shares Fraction, source data and this written
argument; it is not independent human or formal mathematical review.
