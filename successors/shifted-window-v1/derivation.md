# Beam RMS with an arbitrary observation start

Last updated: 2026-11-21

Keep the [accepted initial-rest beam](../sine-onset-v1/derivation.md) and its
[whole-cycle study](../finite-cycle-v1/derivation.md) unchanged. K is the positive
fixed-spin stiffness form, M the mass form, A=M^-1K and 0<nu<sqrt(lambda1).
For q sin(nu*t), t>=0, and zero incremental displacement and velocity,

```
g=(K-nu^2*M)^-1 q, y0=K^-1 q, Y=||y0||_K^2>0,
u(t)=g sin(nu*t)-nu A^-1/2 sin(A^1/2*t)g,
P=||g-y0||_K/sqrt(Y), S=nu||g||_M/sqrt(Y), L^2=P^2+S^2.
```

No initial state, forcing law, damping or material property is newly identified.
The observation interval is [a,a+T], for any a>=0. It is shifted within this
same solution; the initial condition is not reset at a. Define

```
R_(a,T)^2 = integral_a^(a+T) ||u(t)-y0 sin(nu*t)||_K^2 dt
            / (Y * integral_a^(a+T) sin(nu*t)^2 dt).
```

The denominator is the actual sine-reference energy. Replacing it by Y*T/2
for a general duration changes the functional and is not allowed here.

## A uniform denominator and numerator bound

Write I=int sin(nu*t)^2 dt. Direct integration gives

```
I=T/2-sin(nu*T)*cos(2*nu*a+nu*T)/(2*nu),
T/2-1/(2*nu) <= I <= T/2+1/(2*nu).
```

I is positive for every T>0; the displayed lower bound is useful when nu*T>1.
At any exact half-cycle length nu*T=k*pi, k a positive integer, I=T/2 for
every start. These identities do not require phase independence or averaging
over observation starts.

Use mass-orthonormal eigenmodes with frequencies w_j>=sqrt(lambda1). In the
K-energy normalized error, the forcing and free coefficients are
a_j=nu^2*g_j/(w_j*sqrt(Y)) and b_j=nu*g_j/sqrt(Y). Hence sum(a_j^2)=P^2,
sum(b_j^2)=S^2. Spatial orthogonality removes all cross-mode terms. Put
J_j=int sin(w_j*t)^2 dt and C_j=int sin(nu*t)sin(w_j*t) dt on the same window.
Then

```
R^2-L^2 = [sum b_j^2*(J_j-I)-2*sum a_j*b_j*C_j] / I.
```

Endpoint sine differences have absolute value at most two, so
|J_j-T/2|<=1/(2*w_j). Cauchy–Schwarz gives
sum(b_j^2/w_j)<=P*S/nu. Product-to-sum integration also gives, uniformly in a,

```
|C_j| <= 1/(w_j-nu)+1/(w_j+nu)
       = 2*w_j/(w_j^2-nu^2).
```

For any accepted ell<=lambda1 with beta=nu^2/ell<1, the cross numerator obeys

```
2*sum |a_j*b_j*C_j|
 <= 4*nu^3/Y * sum |g_j|^2/(w_j^2-nu^2)
 <= 4*P^2/[nu*(1-beta)].
```

Combining these estimates and the actual reference lower bound yields

```
B=P*S+S^2+8*P^2/(1-beta),
|R_(a,T)^2-L^2| <= B/(nu*T-1),  nu*T>1.
```

For exact half-cycle durations the reference correction vanishes, giving

```
H=P*S+8*P^2/(1-beta),
|R_(a,T)^2-L^2| <= H/(nu*T),  nu*T=k*pi.
```

Finite spectral projections and the displayed summable bounds justify the
continuum identities by dominated convergence. No finite Ritz spectrum or time
grid replaces the continuum operator. Separate modal phases need not be
simultaneously attainable: these are conservative upper bounds, not sharp phase
suprema. The older onset-aligned whole-cycle cancellation is stronger and remains
valid in its own narrower observation class.

## Continuous lengths and endpoint conventions

Let r=nu*T/(2*pi). For every start and every real r>=c with 2*pi*c>1, the
universal bound is B/(2*pi*c-1). At a fixed exact half-integer r, H/(2*pi*r)
is stronger. A lower bound c that happens to be a half integer does not make
every longer real duration a half integer. The continuous-tail family always
keeps B and the denominator correction.

Use accepted P/S upper endpoints and ell lower endpoint, then round H and B
upward once to a 128-bit dyadic grid. Reuse the accepted lower bound pi_lo for
true pi. Squared intervals are [max(0,L_lo^2-delta),L_hi^2+delta]. The upper
endpoint <=b^2 certifies; the lower endpoint >b^2 refutes. Decisions use exact
fractions, not rounded RMS displays.

With strict margin m=b^2-L_hi^2 for certification, or m=L_lo^2-b^2 for
refutation, the registered continuous cutoff is

```
c0=(1+B_upper/m)/(2*pi_lo).
```

Certification covers r>=c0; refutation covers r>c0. At the latter endpoint the
registered lower equals b^2, so it cannot refute. Whole-cycle lower boundaries
are ceil(c0) for certification and floor(c0)+1 for refutation, at least one.
For exact half-cycle counts k, replace the ratio by H_upper/(pi_lo*m), with
the same ceil/strict-floor convention. The audit searches these integer gates
by doubling and binary search and checks the preceding integer.

These are sufficient cutoffs of conservative numerical enclosures. They are not
actual minimum observation lengths, physical acquisition requirements or sharp
finite-time values. A parent interval without strict margin stays unresolved.

## An exact phase control

One mode with w=2nu has P=1/3, S=2/3 and L^2=5/9. Take T=pi/(2*nu).
For starts a=0 and a=pi/(2*nu), the reference integral is pi/(4*nu), while
the forcing/free cross integrals are respectively +2/(3*nu) and -2/(3*nu).
Direct substitution gives

```
R_(0,T)^2=5/9-32/(27*pi),
R_(pi/(2*nu),T)^2=5/9+32/(27*pi).
```

Thus the same duration can lie below or above the long-time result as its start
changes. The controls illustrate the issue; they are not a phase-coverage proof
or blade measurements. The theorem above covers the full continuum of starts.

All 26 views,156 queries and old source-domain exclusions remain. Eight duration
boundaries and two quantifier families give 2,496 windows/7,488 budget roles.
Two timing cards per old budget give 936 threshold roles. Source P/S/L, continuum
spectral bounds, true-pi box and period intervals are reused in place. The declared
rational pi_token spin/forcing operator remains unchanged; its mathematical
period uses true pi and is not silently set to an exact RPM clock recipe.

The classical particular/complementary context was rechecked in
[Penn State Mechanics Map](https://mechanicsmap.psu.edu/websites/16_one_dof_vibrations/16-4_undamped_harmonic/16-4_undamped_harmonic.html)
and [MIT section 2](https://ocw.mit.edu/courses/res-8-009-introduction-to-oscillations-and-waves-summer-2017/mitres_8_009su17_lec5.pdf).
They supply no measured blade or proof of this continuum window bound. This is
a local derivation, with no novelty-priority claim, formal proof checker or
independent physical confirmation. Stress, material life, damping, spinup,
aeroelasticity and native/consumer admission remain outside the result.
