# Continuous-speed harmonic crossings

Last updated: 2026-11-17

The [frozen modal predecessor](../blade-modes-v1/README.md) solves
`(Kb+kappa*G) phi=lambda*M phi`, where
`kappa=mu*Omega^2*L^4/EI`. A kinematic harmonic hP has
`lambda_drive=h^2*kappa`. A crossing therefore makes
`[Kb-kappa*B_h] phi=0`, with `B_h=h^2*M-G`.
This algebra retains the same unloaded straight uniform flap model, source
geometry, partial material properties and centrifugal prestress. No new
force amplitude, damping, material or operating assumption is inferred.

`B_h` can be indefinite, while clamped bending `Kb` is positive definite.
Write `Kb=L L^T` and `C=L^-1 B_h L^-T`. Congruence gives

```
Kb-kappa*B_h = L*(I-kappa*C)*L^T.
```

For real symmetric C, a positive eigenvalue mu contributes one zero at
`kappa=1/mu`; nonpositive eigenvalues contribute none for positive speed.
Inertia at the range endpoint counts all crossings with multiplicity.
It cannot lose an even number of crossings between RPM samples. This is an
algebraic finite-basis result; the numerical implementation uses guarded
floating Decimal arithmetic and is no interval-certified continuum theorem.

The primary uses Hermite matrices and signed banded LDL inertia to isolate
each crossing over the full range. An ambiguous pivot is refused; alternative
split positions evaluate actual counts rather than assigning an arbitrary
epsilon sign. A root at the range boundary or repeated-pole mode ambiguity
remains unresolved. Shape inverse iteration uses consistent mass normalization.

The independent route uses global polynomial exact integrals and Cholesky
whitening of Kb, then a complete Jacobi spectrum. The standard symmetric
generalized-eigenproblem convention requires a positive definite metric:
[Netlib LAPACK DSYGV documentation](https://netlib.org/lapack/lapack_routine_v3.7.1/dsygv.f).
Here that metric is Kb in `B_h*x=mu*Kb*x`. Treating B_h itself as positive
definite would be incorrect. No LAPACK package is installed or invoked;
existing frozen standard-library polynomial/linear-algebra helpers are reused.
The congruence, count proof and critical-speed specialization above are our
derivations, not a new transcription of a rotor report.

Physical conversion uses the parent's fixed decimal pi and
`RPM=60*sqrt(kappa*EI/(mu*L^4))/(2*pi)`. The frequency on hP is `h*RPM/60Hz`.
The two nested conforming spaces provide numerical refinement comparisons.
They do not supply a continuum root-count enclosure, material uncertainty or
an exact physical critical speed. Negative inertia of this *dynamic* stiffness
means some natural frequencies lie below the driving line; it does not imply
loss of positive static stiffness or structural instability.

For a unit-mass shape `integral(phi^2)=1`, report overlaps `integral(phi)` and
`integral(2s*phi)`. Cauchy bounds their squares by1 and4/3. A nonzero overlap
shows mathematical participation of an authored spatial load shape. Actual
forcing spectra, amplitude, damping and nonlinear response are unknown;
these projections do not establish a physical resonance or fatigue condition.
Normalized mode amplitude remains arbitrary. All predecessor exclusions,
including shear/rotary inertia,lag/torsion,aeroelasticity and qualified strength,
remain in force.
