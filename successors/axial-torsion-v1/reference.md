# Restoring axial inertia without changing the reference dead load

This derivation starts from the frozen [parent sectional energy](../prestressed-torsion-v1.0.1/reference.md).
Static axial strain was eliminated there and its kinetic energy was suppressed.
Here the same static equilibrium, prescribed reference tension and finite-angle
section potential are retained. Only the small-perturbation axial inertia is
restored. The reference centrifugal load still does not respond to extension.
No new equilibrium, measurement, parameter fit or physical mode assignment is added.

## Mass-normalized second variation

Let θ(s) be an admitted static pitch with s=x/L. Put

```
d = Ip/(A L²),  chi = EIp/(GJ),  h(s)=sqrt(d)*θ'(s),
k(s)=a(s)+3bθ'(s)²,  V(s)=ηcos(2θ(s)).
```

The axial perturbation is normalized as `v=sqrt(A/Ip)*δu`. Its kinetic energy
then has the same coefficient as the torsion perturbation φ: both are
`ρIp L/2` times the integral of squared time derivative. The parent's time
scale remains `scale=GJ/(ρIp L²)`, so ω²=scale*λ.

Completing the square in the original, uneliminated elastic Hessian gives

```
Energy(v,φ) = ∫[chi(v'+hφ')² + kφ'² + Vφ²]ds,
Mass(v,φ)   = ∫[v²+φ²]ds.
```

The root has v=φ=0. At the tip both natural dynamic fluxes vanish. Trial
half-wave sines have zero derivatives there and satisfy those conditions.
The matrix coefficient in the gradient form is

```
B(s) = [[chi, chi*h], [chi*h, k+chi*h²]].
```

The axial/torsion cross term is retained. The scalar parent energy is recovered
by minimizing over axial strain with its mass set to zero; restoring a finite
mass is a different eigenproblem. A displacement transformation with its
transformed slave mass retained would also be a different approximation.

This model includes neither axial centrifugal feedback nor bending/lag,
gyroscopic, aerodynamic, restrained-warping or damping terms. Its two-field
positivity is not a proof of physical rotor stability. The inherited static
strain screen does not bound an unspecified vibration amplitude.

## A continuum ratio bound independent of spectral truncation

For a torsion test φ define the massless axial displacement
`v0(s)=-∫0^s h(t)φ'(t)dt`. Write v=v0+z. The energy separates into
`chi*||z'||² + E_QS(φ)`, where E_QS is the parent scalar energy.
Integration by parts gives
`v0=-hφ+∫0^s h'(t)φ(t)dt`. The mixed-boundary Poincare inequality gives
the integration operator L² norm at most2/π. Consequently

```
||v0|| <= H||φ||,
H = ||h||∞ + (2/π)||h'||∞.
```

The parent static flux bound gives |θ'|<=Q=η_max/2. Its equation gives
`|θ''|<=T2=η_max/2+A1*Q`, where
`A1=η_max*(Ip/ΔI)*(r0/L+1)`. Thus a computable bound is
`H<=sqrt(d)*(Q+2*T2/π)`. For the exact constant-angle/zero-spin equilibria,
h=0 and H=0 instead of using this generic bound.

Let A_x be the positive axial operator `-chi*d²/ds²` with root Dirichlet and
tip Neumann conditions. Its first eigenvalue is `Λ_A=chi*π²/4`. The admitted
parent first scalar eigenvalue λ_QS has upper bound U. Require U<Λ_A.
For any λ<=U the axial resolvent is positive and

```
A_x(A_x-λ)^(-1) <= c I,  c=1/(1-U/Λ_A).
```

To see the comparison directly, minimize the full form Energy-λ*Mass over z.
The minimizer satisfies `(A_x-λ)z=λv0`; substitution yields

```
E_QS(φ) - λ||φ||² - λ<v0,A_x(A_x-λ)^(-1)v0>.
```

This is nonnegative for every φ when
`λ<=λ_QS/(1+cH²)`. The full first eigenvalue is therefore at least this
value. Conversely, using the scalar first eigenfunction with v=v0 in the full
Rayleigh quotient gives λ_full<=λ_QS. The continuum first-frequency ratio is

```
1/sqrt(1+cH²) <= f_full/f_QS <= 1.
```

The bounds use outward parent/scalar arithmetic and the worst-case axial gap.
They cover the full two-field continuum problem under the written model,
without assigning a point value to either continuum eigenfrequency.

When η>0, the admitted pitch remains strictly between0 andπ/2, and
λ_QS>max(V), the static derivative is nonzero and the scalar fundamental mode
has nonzero derivative. Then v0 is nonzero and the Rayleigh upper comparison
is strict: f_full<f_QS. This is a qualitative strict result. The displayed
ratio interval still has numerical upper endpoint1; no positive numerical
distance from1 is claimed solely from strictness. At zero coupling, the
axial gap check makes the first-frequency equality exact.

A separate Young inequality gives

```
Energy >= (chi/2)||v'||²
          +(1-chi*h_max²)||φ'||² - η_max||φ||².
```

The proof checks both diagonal Poincare lower bounds are positive. This
establishes two-field coercivity in the stated parameter range.

## Finite spaces, paired comparisons and exact matrix roots

Both fields use the same nested orthonormal functions
`sqrt(2)*sin((2j+1)πs/2)`. The mass matrix is the identity. The primary route
builds block stiffness matrices using Simpson integration of inherited
piecewise-linear static profiles, exact analytic uniform axial diagonal terms,
and a Newton-generated point inverse for the static cubic law.

For a finite block matrix K, the matched massless axial pencil is

```
K - λ*diag(0_axial,I_torsion).
```

Its finite eigenvalues are those of the axial Schur complement. The separately
projected scalar parent operator integrates kφ'²+Vφ². It need not equal the
finite Schur complement: the slave displacement v0 may not lie in the finite
axial space. That projection gap is retained. The paired full/Schur comparison
isolates restoring mass inside the same finite coordinates; it is not silently
substituted for the continuum parent comparison.

A separate numerical construction uses Gauss quadrature of the sine integral,
bracketed inversion of the monotone cubic law, and outer products of the
unexpanded square `chi(v'+hφ')²`. It checks the finest full and projected scalar
matrices. This is numerical solution verification with disclosed shared input
physics, not an independent physical experiment or interval quadrature certificate.

Primary Jacobi roots are enclosed at a frozen radius in the serialized matrices.
All decimal strings are parsed as exact rationals. A common positive scale
makes each shifted pencil integer. Symmetric fraction-free Bareiss elimination
gives exact leading principal minors; their sign ratios give inertia. Zero
leading minors are refused, not assigned a sign. Root endpoints must have
the registered indexed counts. The same argument verifies the singular-mass
Schur pencil because its positive axial block contributes no negative inertia.
Eigenvector norms, residuals and axial mass fractions are checked separately.

These certificates concern the serialized finite matrices only. They exclude
quadrature, static-background and spatial-truncation errors. Higher continuum
point frequencies are not enclosed by these counts. A tiny paired shift may
remain numerically unresolved; that outcome is retained even when the continuum
theorem establishes qualitative strict softening. Mode mass fractions are
numerical coordinates, not observed mode assignments or dynamic stress amplitudes.

## Source and physical boundary

All36 static backgrounds, their scalar proofs and27PASS/9FAIL authored static
strain screens are pinned and reused. No new static solve or admission is
introduced. The partial NASA E/density and authored isotropic nu values retain
their original scope. Both earlier replay failures and corrected versions remain
unchanged. The derivation, parent scalar arithmetic and section model are trusted;
there is no independent formal checker, physical error estimate, material or
mode identification, qualified strength/fatigue, flight or control authority.
