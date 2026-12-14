# Fixed-moment blade profiles under steady spin

Keep the three line densities and authored stock from the
[stationary study](../blade-balanced-modes-v1/README.md). Use the same
axial equilibrium as its low-spin extension, with each profile generating
its own centrifugal tension. This study compares first flap frequency at
the fixture's 1,500 rpm and bounds pairwise ordering over closed bands
of common steady speeds. All point and band roles are in the
[protocol](protocol.json).

Let g = u″ on dimensionless span and put A(k) = I + k C, with
k = (rpm π / 30)² μ L⁴ / EI. In curvature space B is the modal mass
operator and C the geometric stiffness operator. Let J g and J² g
be the first and second antiderivatives from the clamp. Then

    B g(t) = integral_t^1 (x-t) m(x) J²g(x) dx
    C g(t) = integral_t^1 N(x) Jg(x) dx
    N(x)   = integral_x^1 (eta+s) m(s) ds

Here m is relative line density, eta = r₀/L, and C is positive. The
dimensionless squared first frequency s(k) is the reciprocal of the
largest eigenvalue of the positive compact operator A⁻¹/² B A⁻¹/².
By min-max, its second eigenvalue is bounded above by beta = tr(B) − L₀,
where L₀ is the parent's certified stationary lower bound on the largest
eigenvalue of B. This uses A ≥ I and positivity of the stationary spectrum.
[Rotating beam weak form](../blade-modes-v1/reference.md)

For a polynomial curvature trial g, set p = ⟨g,g⟩, z = ⟨g,Cg⟩ and
b = ⟨g,Bg⟩. The Rayleigh quotient of the inverse operator is
rho = b/(p + k z). Define the residual numerator

    h(k) = p B g - b g + k (z B g - b C g).

If rho > beta, the top-eigenvalue Temple estimate gives

    lambda1 <= rho + ||h(k)||² / [(p+k z)² (b-beta(p+k z))].

The normalized transformed residual uses A⁻¹/², a contraction.
The spectral polynomial (lambda1 − t)(t − beta) has nonpositive
expectation over the spectrum, which gives the stated inequality.
Taking reciprocals and using 1/(rho + e) ≥ 1/rho − e/rho² yields

    R(k) - d(k) <= s(k) <= R(k)
    R(k) = (p+k z)/b
    d(k) = ||h(k)||² / [b² (b-beta(p+k z))].

On [k_lo, k_hi] the residual norm squared is a convex quadratic. Bound
it by the larger endpoint value and use the positive denominator at
k_hi. To order two profiles at the same speed throughout the band,
subtract their affine R functions and use the smaller of the two
endpoint differences minus the proposed faster profile's uniform
defect bound. A positive margin proves the order over the closed band.
The rational π enclosure widens all bands outward in k. At the
scheduled speeds the squared-frequency intervals are converted to
outward Hz bounds.
[Residual bounds for self-adjoint operators](https://arxiv.org/abs/math/0511408)

Shifted Legendre curvature trials come from projected power iteration
using Decimal arithmetic and fixed quantization. All energy, residual,
spectral-gap and ordering decisions use exact rational arithmetic on
the resulting trial. The independent audit reconstructs these quantities
using polynomial expansions local to each density span. The study
preserves both point trial degrees and every visited band, including
indeterminate comparisons. The claims are conditional on the authored
undamped linear beam model.

## Reproduction

    python3 -B -m unittest discover -s tests
    python3 -B run.py seal
    python3 -B run.py capture --freeze-sha256 FREEZE
    python3 -B run.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
    python3 -B audit.py --freeze-sha256 FREEZE --study-sha256 STUDY

Use seal and capture only on a fresh version. The first-attempt marker
precedes the modal calculation. Replay and audit are read-only.
