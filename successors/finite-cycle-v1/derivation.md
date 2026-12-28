# Whole-cycle finite RMS bounds for the unchanged undamped beam

The [sine-onset parent](../sine-onset-v1/derivation.md) fixes a positive
self-adjoint clamped beam at constant spin, a nonzero spatial load q, zero
incremental initial displacement/velocity and q sin(nu t), with
0<nu<omega1=sqrt(lambda1). No material coefficient, force or initial condition
is identified from observations. The primary context references
[Penn State Mechanics Map](https://mechanicsmap.psu.edu/websites/16_one_dof_vibrations/16-4_undamped_harmonic/16-4_undamped_harmonic.html)
and [MIT driven-oscillator section2](https://ocw.mit.edu/courses/res-8-009-introduction-to-oscillations-and-waves-summer-2017/mitres_8_009su17_lec5.pdf)
were rechecked for the particular/complementary decomposition. They supply no
new blade measurements or the continuum certificate below. No novelty-priority
claim is made for this local derivation.

Let A=M^-1K, g=(K-nu^2 M)^-1q, y0=K^-1q and Y=||y0||_K^2>0. Set

    h=g-y0=nu^2 A^-1 g,
    P=||h||_K/sqrt(Y), S=nu||g||_M/sqrt(Y),
    L^2=P^2+S^2.

The exact initial-rest solution is

    u(t)=g sin(nu t)-nu A^-1/2 sin(A^1/2 t)g.

Only the temporal functional changes here. Retain all old forms, accepted norm
enclosures, continuum frequency bounds, source labels and failed outcomes.

## Exact integral over N whole forcing cycles

For an integer N>=1 define T=2*pi*N/nu and

    R_N^2 = integral_0^T ||u(t)-y0 sin(nu t)||_K^2 dt
            / integral_0^T ||y0 sin(nu t)||_K^2 dt.

The denominator is exactly Y*T/2. It is positive; no instantaneous sine norm
is used at its zeros. Expand g in mass-orthonormal eigenmodes with positive
frequencies omega_j>=omega1. Spatial Korthogonality removes cross-mode terms.
Within each mode,

    average sin^2(omega t) = 1/2-sin(2 omega T)/(4 omega T),
    average sin(nu t)sin(omega t)
      = nu sin(omega T)/(T*(omega^2-nu^2)).

The second identity uses nu*T=2*pi*N, so the two boundary sine phases agree.
It is stronger than independently bounding the two frequency denominators.
Direct substitution gives the exact modal identity

    R_N^2-L^2
      = -nu^2/(2*T*Y) sum_j |g_j|^2 sin(2 omega_j T)/omega_j
        -4*nu^4/(T*Y) sum_j |g_j|^2 sin(omega_j T)
                               /[omega_j*(omega_j^2-nu^2)].

The sums are absolutely controlled below. Finite spectral projections followed
by dominated convergence justify the identities in the continuum energy space;
no finite Ritz spectrum is substituted for the continuum operator.

## A global O(1/N) certificate from accepted moments

Cauchy-Schwarz gives

    nu^2/Y sum |g_j|^2/omega_j <= P*S/nu.

Also omega/(omega^2-nu^2) decreases for omega>nu. Since
P^2=nu^4/Y sum |g_j|^2/omega_j^2, the second sum is bounded by
P^2*omega1/[nu^4*(omega1^2-nu^2)]. Therefore, with alpha=nu/omega1<1,

    |R_N^2-L^2| <= C/N,
    C = [P*S/2+4*alpha*P^2/(1-alpha^2)]/(2*pi).

This holds for every positive integer N, without damping, a finite-time solve,
modal phase estimates or a time-sampling grid. Both endpoints of the parent
Linterval remain accepted old evidence. Replace P,S by their accepted upper
endpoints and lambda1 by its accepted continuum lower bound ell. The expression
is increasing in P,S and alpha. An outward upper for sqrt(nu^2/ell) and a lower
for true pi produce a rigorous C_upper. The registered squared enclosure is

    max(0,L_lower^2-C_upper/N) <= R_N^2 <= L_upper^2+C_upper/N.

These enclosures nest with N and retain any parent interval gap as N increases.
The actual finite RMSneed not be monotone. The bound is sufficient and can be
conservative; it does not determine exact transient motion or an actual minimum
observation duration. This theorem is for windows from onset over whole forcing
cycles. It is not extended to arbitrary shifted or noninteger windows.

## Integer thresholds and decision boundaries

Compare exact squared endpoints to b^2, not rounded square-root displays.
An upper<=b^2 certifies and a lower>b^2 refutes. Equality at the lower endpoint
does not refute. Let U=L_upper^2 and D=L_lower^2. If U<b^2, the smallest
positive integer justified by this enclosure for every later integer window is

    max(1,ceil(C_upper/(b^2-U))).

If D>b^2, strict refutation requires

    max(1,floor(C_upper/(D-b^2))+1).

When the parent enclosure crosses/touches the budget, this certificate gives no
finite threshold. That is neither physical impossibility nor a proof that an
actual finite trace cannot pass. The code verifies the threshold and its previous
positive integer directly. The auditor independently finds it by doubling and
binary search, using the exact strict/nonstrict inequalities.

## Finite-time controls and clock meaning

One mode with omega=2nu has P=1/3,S=2/3. At every whole forcing cycle both
boundary sine terms vanish and R_N^2=L^2=5/9, although C remains positive.
For omega=5nu/4, P=16/9,S=20/9 and L^2=656/81. The sine-square correction
vanishes, but sin(omega*T)=sin(5*pi*N/2) changes sign. N=1 is strictly below
the long-time limit, N=2 equals it, and N=3 is strictly above it. Hence neither
monotonicity nor a one-sided finite interpretation of the limit is assumed.
A two-mode orthogonal mixture checks the moment/Cauchy recipe separately.
These are authored analytic controls, not independent blade observations.

The parent uses a declared finite rational pi_token to define its numerical
spin/forcing operator. Preserve that exact nu^2 and its accepted spectral bounds.
The mathematical period of sin(nu*t) is 2*true_pi/nu. Consequently the new time
interval uses independently certified true pi; it does not silently replace
the old operator or assert exact equality with N/(forcing_order*rpm/60).
The primary sums atan(1/2)+atan(1/3); the auditor uses the Machin identity.
Alternating tails and rational tangent identities certify both formulas, then
both round outward on a128bit dyadic grid. Scalar roots use isqrt versus a
separate integer Newton implementation. Neither method calls binary floating
transcendental functions. The older pi_token is not treated as measured clock
calibration, and no new physical clock evidence is acquired.

## Complete cohort and limits

All26views,156queries and468old budget roles expand over N=1,2,5,10,100,1000:
936windows,2808budget roles and468integer-threshold roles. The42positive,
nonzero-pattern,below-certified-mode queries have252conditional windows.
Missing NASApatterns,zero aerodynamic denominators,zero sine frequencies and
above-certified-mode queries keep their separate parent labels at every window.
Old outside-declared-domain source labels remain even where mathematics is
available. Missing/zero values never become budget passes.

All inputs/outcomes were exposed before the local freeze. No held-out physical
validation or external preregistration is claimed. Accepted source norms and
continuum certificates are reused in place; no old beam,mass or residual solve
is rerun. The independent auditor checks scalar arithmetic and the complete
matrix, with shared Fraction,source IO and written theory. There is no separate
arithmetic library,formal proof assistant or independent human review.

This remains an undamped fixed-spin energy-norm model. It supplies no material
law,stress,life,damping,real force spectrum,initial-state calibration,rotor
spinup,aeroelasticity or native/consumer applicability. No empirical source body,
measurement,installation,publication,hardware,operation or recovered-laptop merge.
