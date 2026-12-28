# Static-approximation error over a continuous damping family

The [accepted spectral study](../bending-dynamics-v1/derivation.md) owns the
fixed radial beam, its positive mass form M, stiffness K and continuum first
squared-frequency enclosure. We add only the hypothetical viscous operator
C=alpha M, alpha>=0 in s^-1. A particular alpha is one system with a common
mass-proportional rate at all modes, speeds and forcing frequencies. An interval
describes a family of these systems, not temporal rate modulation or independent
modal damping ratios. No measured material damping enters.

The [NPTEL phasor lecture](https://archive.nptel.ac.in/content/storage2/courses/112101096/Mod%2011/Lect2/11.2_3.html)
was read as HTML on 2026-11-21 for velocity-proportional damping and phase
context. Embedded equation images were not inspected, and no damping value or
operating recommendation is taken from it. The equations below are derived here.
The older [forced-response model](../blade-forced-response-v1/reference.md)
also used mass-proportional damping, but its finite responses and reference-rate
recipe are separate evidence and are not substituted into this continuum bound.

For an M-orthonormal mode of squared frequency lambda, the particular response
and static coefficient satisfy

```text
(lambda - nu^2 + i alpha nu) u = f,     lambda u0 = f,
(u-u0)/u0 = (nu^2 - i alpha nu)/(lambda-nu^2+i alpha nu).
```

Set t=nu^2. The squared error multiplier is
F=(t^2+alpha^2 t)/((lambda-t)^2+alpha^2 t). For lambda>t it decreases with
lambda. Expanding in the source eigenbasis diagonalizes both M and K and
the new C, so the squared sharp uniform K-energy relative-error norm over
nonzero spatial loads is F(lambda1,t,alpha), attained by first-mode forcing.
The same quantity compares complete steady harmonic RMS energies, not an
arbitrary finite observation window or an initial-rest trajectory. Static
frequency zero retains the parent constant-load identity; it is not the
relative RMS of an identically zero sine input.

At fixed lambda,t, differentiation with respect to A=alpha^2 gives

```text
dF/dA = t lambda (lambda-2t) / ((lambda-t)^2+A t)^2.
```

The sign is constant in A. Thus a closed nonnegative alpha interval has both
its minimum and maximum at an endpoint, including a flat function when
lambda=2t. If t>0 and lambda>2t, every positive rate increases error relative
to zero rate through its phase contribution. When t<lambda<2t it decreases
error; at lambda=2t the error is one for every rate. These statements concern
accuracy of the static approximation, without material, response-amplitude,
resonance-crossing or safety conclusions.

Each endpoint F decreases with lambda in the proven subcritical domain.
The pointwise maximum G and minimum H of the two endpoint functions therefore
also decrease. If L<=lambda1<=U and t<L, then

```text
G(U) <= max_alpha F(lambda1,t,alpha) <= G(L),
H(U) <= min_alpha F(lambda1,t,alpha) <= H(L).
```

These exact rational brackets cover every damping rate in the card. The
first gives robust all-rate/all-load certificates or some-rate uniform
refutations. The second can refute the uniform load budget at every rate.
An every-rate refutation allows the offending load to depend on the rate;
it does not state every spatial load fails. Squared budgets avoid any display
rounding. The alpha=0 card must reproduce all 468 exact parent decisions and
their squared intervals. No frequency/display correction is applied again.

If t reaches the source lower spectral bound, we preserve the parent separation
boundary. Positive damping can regularize a particular resolvent, but this
stage does not know the closest higher eigenvalue and does not extend its
sharp norm formula across the first mode. All source domain labels remain.
Earlier initial-rest and observation-window results remain undamped statements
at their frozen paths; no transient result transfers to the new system.

The independent audit uses normalized coordinates x=t/lambda and
h=alpha^2 t/lambda^2, without importing the primary kernel or recomputing the
beam spectrum. Source arithmetic, Fraction and the written theory are shared.
This is not a formal program proof, a measured damping estimate or rotor
qualification. Physical material damping, load/clock identification, coupled
mechanics and intended-use validation remain open.
