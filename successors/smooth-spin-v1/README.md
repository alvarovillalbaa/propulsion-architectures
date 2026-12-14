# Smooth periodic centrifugal stiffness

The [jump model](../periodic-spin-v1/README.md) alternates two
centrifugal stiffness values instantaneously. This paired study uses
the same 1,500–3,000 rpm endpoints, positive mass damping, all nine
dwell pairs and three Galerkin dimensions. It replaces the two
instantaneous changes by equal-duration ramps. The 27 jump controls
reproduce the parent characteristic polynomial coefficients.

Let lambda denote squared speed divided by squared reference
frequency. Each ramp interpolates lambda from its first value to its
second with the cubic s(u) = 3u² − 2u³, for 0 ≤ u ≤ 1. Both lambda
and its first derivative join the plateaus continuously. Both speeds
are positive, so speed has the same continuity. The budget
E' = −alpha q'ᵀ M q' + lambda' qᵀ G q / 2 contains the work from
the prescribed coefficient change. Centrifugal stiffening and
rotation-dependent natural frequencies also appear in [NASA's
prestressed fan-blade analysis](https://ntrs.nasa.gov/citations/20250005209).

- **Fixed period.** The two ramps replace one ramp-duration from
  each plateau. This preserves the cycle integral of lambda as
  well as the period.
- **Fixed plateaus.** Keep both parent plateau times and add the two
  ramps. The period increases and the mean lambda moves toward the
  midpoint of the two endpoint values.

## Numerical certificate

On a substep, the rescaled generator is B(x) = Σ Bⱼ xʲ and the
fundamental matrix starts at X(0) = I. Coefficients satisfy
k Xₖ = Σ Bⱼ Xₖ₋ⱼ₋₁ over 0 ≤ j < k. Subdivide until the integral
of the scalar norm majorant on a complex radius-four path is at most
two. Linear ODE solutions with polynomial coefficients are analytic.
The straight-path integral bounds the matrix norm on that circle by
exp(2) < 8. Cauchy's coefficient bound gives an omitted sum at x = 1
of at most 8 / (3 · 4⁴⁸). Rational coefficients and 160-bit dyadic
outward rounding enclose that tail and each ordered product. The
same real-root sign and Schur–Cohn certificates as in the parent
classify the result. Lack of either certificate is unresolved.

The independent audit solves the second-order displacement equation
directly in monomial coordinates on two Decimal meshes and
rebuilds characteristic
coefficients from principal minors. It starts at a different phase and
checks the determinant against mass damping over the entire period.
Its numerical checks corroborate the dyadic certificates.

The model covers prescribed scalar stiffness and small-amplitude
out-of-plane motion. The finite grid leaves intervening ramp times,
other profiles, continuum convergence, acceleration coupling and
rotor validation open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 <recorded-pin>
python3.12 -B crosscheck.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/smooth-spin-findings.md) · [Verification](../../docs/results/2026/11-26/smooth-spin-verification.json)
