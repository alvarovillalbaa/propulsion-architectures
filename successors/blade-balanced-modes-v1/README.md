# First flap mode with fixed mass, centroid and polar inertia

Use the archived three-quarter-span centrifugal-force witness, its
complement and the uniform trim reference. The [protocol](protocol.json)
selects the highest attained parent load level before any frequency
calculation. The three profiles have identical first three mass moments,
the same load-bearing section and the same structural material. This is
a comparison of those three profiles in one authored beam.
[Parent load study](../blade-balanced-mass-v1/README.md)

## Stationary continuum enclosure

Use dimensionless span `x` and let `m(x)` denote line density relative to
the structural line density `mu`. Express each clamped displacement as
`u(x)=∫₀ˣ (x−t) g(t) dt`, where `g=u''` is square-integrable. Bending
energy in these coordinates is `||g||²`. Modal mass is `⟨g,Tg⟩`, where
`T=∫ m(x) k_x ⊗ k_x dx` and `k_x(t)=(x−t)_+`. The inverse of the first
dimensionless squared frequency is `lambda=||T||`. The trace exists
because `∫ m(x)||k_x||² dx=∫ m(x)x³/3 dx` is finite.

Project curvature onto `n` equal piecewise constant cells with orthogonal
projection `P`. The compression of `T` has entries `n∫m U_i U_j`, where
`U_i=∫cell_i k_x dt`. The matrix entries are nonnegative. A positive trial
vector gives an exact Rayleigh lower bound `L` and a maximum weighted
row ratio `R` bounding the compression norm above. The residual trace
`delta=tr(T)−tr(PTP)` bounds the norm of the positive complementary
block. For any curvature decomposed as `p+q` across these blocks,
positivity and Cauchy–Schwarz give

```text
<g,Tg> ≤ (sqrt(R)||p|| + sqrt(delta)||q||)²
       ≤ (R + delta)||g||².
```

Thus `lambda ∈ [L, R + delta]` for the continuum operator. The code
integrates the polynomial pieces exactly and exports the rational
endpoints. It displays `sqrt(EI/(mu L_span⁴ lambda))/(2π)` in Hz using
outward rounding. The uniform clamped-free solution gives an analytic
control. The audit uses exact quartic quadrature and integrates the
within-cell variance directly to reconstruct the certificate.
[MIT cantilever derivation](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/9aebe9fc6669d928aa716a5033cc9c9f_lab_1_s04.pdf)

## Sufficient steady-spin interval

For each profile at fixed angular speed `omega`, the centrifugal tension
adds `kappa⟨g,Cg⟩` to bending energy, where `kappa=omega² mu L_span⁴/EI`.
Write `N(x)=∫ₓ¹ m(s)(r₀/L_span+s) ds` and `u'(x)=∫₀ˣ g(t)dt`.
Then `C` is the positive operator of the form `∫ N(x)u'(x)² dx`.
Its trace is `∫ N(x)x dx=∫ m(s)(r₀/L_span+s)s²/2 ds`. Every squared
frequency in the first-mode comparison is at least its stationary value
and at most that value times `1+kappa tr(C)`. For slower profile `s`
and faster profile `f` with stationary inverse eigenvalue enclosures
`[L_s,U_s]` and `[L_f,U_f]`, the order persists for
`0 ≤ kappa < (L_s/U_f−1)/tr(C_s)` when `L_s>U_f`. This is a sufficient
interval for this model. It leaves larger spin speeds undetermined.
[Uniform rotating beam](../blade-modes-v1/reference.md)

## Reproduction

```sh
python3 -B -m unittest discover -s tests
python3 -B run.py seal
python3 -B run.py capture --freeze-sha256 FREEZE
python3 -B run.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B audit.py --freeze-sha256 FREEZE --study-sha256 STUDY
```

Use `seal` and `capture` on a fresh version only. Replay and audit are
read-only. The first-attempt marker precedes the modal calculation.
Corrections after freezing require a versioned deviation. The geometry,
mass cap and material parameters are authored sensitivity inputs.
