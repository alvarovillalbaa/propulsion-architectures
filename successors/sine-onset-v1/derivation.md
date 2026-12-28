# A harmonic particular solution is not a force-onset solution

The same fixed-spin clamped beam is defined by
[bending-dynamics-v1](../bending-dynamics-v1/derivation.md). The scalar
particular/complementary decomposition is illustrated in
[Penn State Mechanics Map](https://mechanicsmap.psu.edu/websites/16_one_dof_vibrations/16-4_undamped_harmonic/16-4_undamped_harmonic.html)
and [MIT driven-oscillator notes, section2](https://ocw.mit.edu/courses/res-8-009-introduction-to-oscillations-and-waves-summer-2017/mitres_8_009su17_lec5.pdf),
read on2026-11-21. They provide oscillator context, not rotor measurements or
the continuum/numerical certificate below. No novelty-priority claim is made.

Fix the inherited spin Omega and write K=aOmega,M=m,A=M^-1K. Its mass-space
eigenfunctions are orthonormal and its positive spectrum is discrete. Set the
incremental body-load equilibrium aside: its constant displacement cancels.
Only q(x)sin(nu*t),t>=0, is added, with incremental u(0)=u_t(0)=0. This is
load onset at constant spin; no rotor angular-acceleration history is modeled.

For 0<nu²<lambda1, let g=(K-nu²M)^-1q and y0=K^-1q. Functional calculus gives

    u(t)=g sin(nu*t)-nu A^-1/2 sin(A^1/2*t)g.

The two initial displacements vanish; the initial velocities nu*g and -nu*g
cancel. Substitution mode by mode proves the forced equation. The second
term is the homogeneous component required by the initial velocity. It
persists without damping; dropping it changes the initial-value problem.

## Long-time relative RMS identity

Compare with y0*sin(nu*t). Let P=||g-y0||_K/||y0||_K and
S=nu*||g||_M/||y0||_K. Define the relative RMS as the square root of the ratio
of the long-time mean squared Kerror to that of the quasi-static sine signal.
Every forced sine square averages to1/2. Each positive-frequency free modal
sine square does too. Cross terms between the forcing and free frequencies
average to0 because nu<sqrt(lambda1). Different spatial eigenmodes are
Korthogonal, including within a degenerate eigenspace after orthonormalization.
Summable energy coefficients justify passing from finite modal sums to the
continuum limit. No incommensurability/ergodicity assumption is needed.

Since ||A^-1/2g||_K=||g||_M, the exact result is

    RMS_relative²=P²+S².

It is a long-time mean-square result; it supplies no finite observation-time
accuracy or averaging convergence rate. The two factors1/2 cancel in the
ratio. It is not an instantaneous relative error, whose denominator vanishes
at sine zeros. For every t, triangle/contraction inequalities separately give

    ||u(t)-y0 sin(nu*t)||_K/||y0||_K <= P+S.

This uses the constant static amplitude and is an upper, not an attained peak.
Neither functional is a displacement, stress or fatigue tolerance.

At exactly nu=0 the prescribed sine input, response and quasi-static signal
are identically0. The actual relative RMS is0/0 and undefined. Its limit as
positive nu decreases to0 is a different statement. The parent's static
particular-amplitude identity remains valid but is not an RMS budget pass.
Missing NASAspatial loads and zero aerodynamic patterns remain distinct.

## Sharp worst-load reference and a worked modal control

In one mass-normalized mode let r=nu²/lambda. Relative to its static amplitude,
the particular difference multiplier is r/(1-r), and the initial-condition
multiplier is sqrt(r)/(1-r). Thus its squared RMS multiplier is

    F(r)²=r*(1+r)/(1-r)².

This increases on0<r<1. The Kenergy norm over all spatial loads is therefore
exactly F(nu²/lambda1), attained by first-mode forcing. It grows as
nu/sqrt(lambda1) at low frequency; the old particular-only norm grows as
nu²/lambda1. A rigorous lambda1lower gives an upper for every source pattern.
A lambda1upper gives a worst-pattern lower, which cannot refute an individual
q. The source-specific calculation below never uses that lower as its own.

For lambda=4,nu=1 and nonzero modal force, P=1/3,S=2/3. The initial-rest
response has relative RMS sqrt(5)/3, versus the particular-only ratio1/3.
Its all-time constant-amplitude error is bounded by1. This is an authored
analytic control, not a physical blade experiment.

## Source-specific mass and RMS enclosures

All old static Galerkin norms/residuals, particular-error intervals and
continuum eigenvalue bounds are accepted pinned evidence. For each positive
frequency query, reconstruct all three p2/4/6dynamic states. Their coefficient,
form and energy/residual hashes must match the original report exactly.
Compute m(v,v) with each separate numerical kernel. If ell<=lambda1 and
c=1-nu²/ell, the inherited weak residual proves

    ||g-v||_K<=Rnu/c,
    ||g-v||_M<=Rnu/(c*sqrt(ell)).

Triangle inequalities give a two-sided mass norm. Static Galerkin
orthogonality supplies the denominator bounds

    ||v0||_K <= ||y0||_K <= sqrt(||v0||_K²+R0²).

Use accepted outward norm/residual endpoints, positive scalar root enclosures
and exact rational arithmetic. Intersect all three Sintervals, then combine
with the accepted source-specific Pinterval by sqrt(P²+S²). Intersect only the
upper with the sharp worst-load upper. Retain all intermediate intersections
and a separate worst-load reference field. No finite Ritz solve substitutes
for the continuum separation gate. Zero denominators never become passes.

The primary reuses frozen polynomial integration/forward elimination and
antiderivative residuals. The auditor reuses frozen closed-basis rational
quadrature/reverse elimination and nested residual quadrature. These kernels
are loaded in place with temporary module aliases restored after import; no
old source is copied, edited or executed through a modified text template.
New scalar root implementations use isqrt versus integer Newton iteration.
Source conversion, exact binary hash format, Fraction, record IO and written
theory are shared. This is numerical proof within the stated model, not a
formal proof assistant or independent physical validation.

All26views/156queries/468budget roles and old outside-domain labels remain.
These are authored sine-onset inputs and an undamped fixed-spin model.
No physical forcing spectrum, initial state, damping, spinup, material life,
gyroscopic/Coriolis coupling, shear/rotary inertia, aeroelasticity or rotor/
consumer qualification follows. Native accounting remains a separate model.
