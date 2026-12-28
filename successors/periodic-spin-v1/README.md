# Periodic centrifugal stiffness in a reduced flap model

Use the [same straight-blade card](../centrifugal-stiffening-v1/README.md)
to ask whether alternating its modeled stiffness gives homogeneous
growth. The nested Galerkin spaces contain one, two and three
clamped-root polynomial trial functions. The positive-damping controls
hold speed fixed. [Centrifugal energy background](https://ntrs.nasa.gov/citations/19740009497)

In dimensionless time, the governing matrices are the mass Gram matrix
`M`, elastic form `K` and centrifugal form `G`. At each authored speed,
the phase dynamics are `M q'' + a M q' + (K + lambda G) q = 0`.
The period transition is the product of the two phase exponentials.
At each speed change, transverse displacement and velocity are kept
continuous. The potential energy changes by
`(lambda_after-lambda_before)/2 * q^T G q`. A periodic change can
therefore supply or withdraw energy even when every fixed phase
dissipates it. The imposed coefficient is the source of modeled work.

An interval Taylor series bounds the phase exponential after scaling
the matrix to infinity norm at most one half. The omitted sum is
bounded in norm by twice the first omitted term of the scalar
exponential. Dyadic outward bounds are preserved through squaring.
The characteristic polynomial uses the resulting interval matrix.
For its even degree and positive leading coefficient, a negative
value at `-1` or `+1` guarantees a real root beyond that endpoint.
For decay, Schur reduction uses the reverse polynomial to reduce
degree while checking strict reflection inequalities. An undecided
case remains unresolved. [Schur–Cohn criterion](https://www2.math.uconn.edu/~olshevsky/papers/schurcohn_s.pdf)

The independent check assembles the forms in the original monomial
coordinates and uses principal minors for the characteristic
coefficients. The certificates concern finite Galerkin spaces. A
speed switch changes only the modeled stiffness, so transition
effects and a continuous physical speed history remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B study.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/periodic-spin-findings.md) · [Verification](../../docs/results/2026/11-26/periodic-spin-verification.json)
