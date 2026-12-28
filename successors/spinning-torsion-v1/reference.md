# Self-consistent twist with one isolated centrifugal effect

The earlier [torsional observable](../torsion-observation-v1/reference.md)
is stationary. Here the centerline is straight, radial and kinematically fixed,
with constant prescribed angular velocity Ω, a uniform isotropic rectangle,
root pitch β and torque-free tip. The pitch axis passes through the mass
centroid. There is no initial twist gradient, aerodynamic load, damping,
eccentricity, bending/lag motion or axial degree of freedom. Root pitch is a
boundary condition, not a measured control response.

[Möhren et al. 2024, section 2.2, equations 15–20](https://link.springer.com/article/10.1007/s13272-024-00737-7)
derive the centrifugal section moment from the mass-point lever arms and the
actual, elastically deformed pitch. Their full paper also contains extension–
twist coupling. Only the section-moment derivation and nearby definitions were
read for this model; their validation cases and broader elastic formulation
are not imported. [Penn State's theory discussion](https://www.acs.psu.edu/drussell/Demos/Torsional/torsional.html)
states the stationary Saint-Venant wave model and its omitted warping/coupling
effects. The present rod keeps those limitations.

## Reduced elastic energy and equations

Let c be the full chord in the rotor plane at zero pitch, t the thickness,
L the span and θ(x) the actual pitch. Section integrals are

```
Ip = ct(c²+t²)/12,   ΔI = ct(c²-t²)/12 >= 0.
```

Integrating the rotating-frame centrifugal potential over the section gives,
up to constants independent of θ, `ρΩ²ΔI sin²θ/2`. The elastic part is
`GJ θ_x²/2`, and the torsional kinetic part is `ρIp θ_t²/2`. Cross terms with
the imposed rotation vanish for a centroidal symmetric section in this pure
torsion kinematic restriction. The centerline-radius contribution is constant,
so the inherited root radius does not enter this isolated term.

This defines the reduced variational model; it does not derive a complete
prestressed three-dimensional solid. In particular, tension–twist coupling,
axial extension, elastic warp corrections, nonlinear elastic rigidity and
gyroscopic coupling to omitted coordinates are excluded. Their contributions
are not proved negligible for this blade. The quadratic Saint-Venant elastic
energy is retained while the section's centrifugal orientation is finite-angle.

With s=x/L, `η=ρΩ²ΔI L²/(GJ)` and `a=GJ/(ρIp L²)`, the static problem is

```
θ'' = η sin(2θ)/2,    θ(0)=β, θ'(1)=0.
```

The first variation gives the negative distributed centrifugal torque
`-ρΩ²ΔI sin(2θ)/2`. Its linearization about the *equilibrated* θ gives

```
H u = -u'' + η cos(2θ(s))u = λu,
u(0)=0, u'(1)=0,    ω²=aλ, f=ω/(2π).
```

Freezing the undeformed pitch instead replaces the variable potential with
`η cos(2β)`. This is a comparison calculation, not the closed equilibrium.
At β=0 and β=π/2 the exact equilibrium is constant and
`λ1=π²/4+η` and `π²/4-η`, respectively. At Ω=0 the earlier stationary
formula is recovered for every prescribed β. These distinct signs prevent
the universal claim that rotation always raises torsional frequency.

## Existence, uniqueness and a continuous profile bound

The inverse of `-d²/ds²` with these homogeneous mixed boundary conditions has
positive Green kernel `K(s,t)=min(s,t)` and sup norm 1/2. Equilibrium is the
fixed point `Tθ=β-η K[sin(2θ)]/2`. Since sine is 1-Lipschitz, T is a contraction
with factor η/2 when η<2. It maps continuous real profiles to continuous
profiles and hence has exactly one fixed point. The elastic energy is coercive
with fixed root value. Its second variation is at least
`∫u'²-η∫u² >= (π²/4-η)∫u² >0` in this domain. The equilibrium is therefore
the unique global minimizer of this reduced model. This proof deliberately
withholds the conclusion for η>=2; it does not assert that every such case is
unstable or lacks a solution.

For a serialized piecewise-linear candidate p on uniform cells of width h,
the audit integrates the linear interpolant of `sin(2p)` against K exactly
using rational hat-function weights. Let r be the maximum nodal map residual
and M the maximum absolute slope of p. Between nodes, the map of this sine
interpolant has second derivative bounded by η/2. Sine interpolation on each
linear-profile cell has second derivative bounded by 4M². Thus

```
||p-Tp||∞ <= r + η h²/16 + η M² h²/8,
||p-θ||∞ <= (r + η h²/16 + η M² h²/8)/(1-η/2).
```

Root-value rounding and finite iteration are included in r. The candidate is
never assumed to solve an exact boundary condition or have zero residual.
The derivative bound M is for the saved interpolant, not the unknown solution.
No grid-convergence observation is substituted for this continuous estimate.
An independent RK4 initial-slope shooting solution provides a separate
numerical control, without receiving the status of a rigorous enclosure.

## First-frequency bounds over the continuum model

The proven profile tube encloses `q(s)=η cos(2θ(s))` on every integration
cell. Rational cell endpoints and directed trigonometry give interval bounds.
Take the exact trial function `φ(s)=sin(πs/2)`, with squared norm 1/2. Each
cell's exact weight is

```
∫a^b φ² ds = (b-a)/2 - [sin(πb)-sin(πa)]/(2π).
```

Positive interval sums enclose the weighted mean of q and q², hence the
Rayleigh quotient R and squared residual V. Since `q>=-η`, min-max gives
`λ2>=9π²/4-η = B`. When R<B, the Temple inequality gives

```
R - V/(B-R) <= λ1 <= R.
```

For completeness, expand the trial in the self-adjoint mixed-boundary
eigenbasis. Each spectral term of `(H-λ1)(H-λ2)` is nonnegative. Its expectation
is `V+(R-λ1)(R-λ2)>=0`, which yields the stated lower bound using B<=λ2.
The lower bound is intersected with `π²/4+min(q)` and the upper with
`π²/4+max(q)`. Positivity establishes linear stability only for the retained
torsional coordinate, not stability of a physical rotor.

[Zhu, Argentati and Knyazev, section 2, equations 3–4](https://arxiv.org/html/1207.3240)
provide primary background for residual/Temple inequalities. The compact
mixed-boundary operator argument and interval implementation here are local
derivations; no independent formal checker is used.

## Arithmetic, inputs and applicability

The new directed Decimal kernel uses 60-digit floor/ceiling operations,
adjacent correctly rounded square-root values, exact rational Machin pi bounds
and 40-term sine/cosine Taylor polynomials with absolute Lagrange remainders
on [-4,4]. Trig interval extension uses the global derivative bound one.
Closed-form section cases bypass unnecessary variable-potential integration.
These primitives and all mathematical derivations remain trusted assumptions.

The parent J enclosure is reused, with its existing independent Prandtl
comparison acknowledged. It is not recalculated or called new section data.
The partial NASA E/density card is retained at its stated temperature;
G=E/[2(1+nu)] uses the three inherited **authored** nu values. All speeds and
root pitches are authored sensitivities. Duplicate zero-spin/end-angle
conditions are controls, not independent observations. Parameter uncertainty,
metrology, mode assignment and physical confidence intervals are not supplied.
No material identification, strength/fatigue allowance, aircraft feasibility,
resonance forcing, full rotor stability or operating authority follows.
