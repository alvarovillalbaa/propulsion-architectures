# Quasistatic extension, tension-torsion and cubic rigidity

This model extends [isolated section torsion](../spinning-torsion-v1/reference.md)
with a prescribed reference tension field and quasistatic axial-strain
elimination. The uniform initially untwisted rectangle retains root pitch β,
torque-free tip, reference span L and root radius r0. The material and section
inputs are exposed inherited values. No measured rotational observation is added.

[Möhren et al. 2024, section 2.1.3, equation 5 and definitions 6–11](https://link.springer.com/article/10.1007/s13272-024-00737-7)
give the finite-rotation, small-strain extension–torsion sectional law. At zero
initial twist gradient, its initial-warp-gradient terms vanish. Its remaining
tension, Saint-Venant and cubic terms motivate this successor. Section 3.1,
equation 22 gives the reference-radius centrifugal tension. Those selected
equations and definitions were inspected; the paper's experiments, finite-
element validation and pretwisted/hollow cases are not imported. We do not
assign their accuracy to this blade. The energy reduction and continuous
error argument below are derived here for the stated restricted model.

## Eliminating axial strain under a prescribed dead load

Let A=ct, Ip=ct(c²+t²)/12 and ΔI=ct(c²-t²)/12. Let F4 be the section integral
of `(y²+z²)²`, and let e=u_x denote the centroidal axial strain. For the retained
small-strain kinematics the axial fiber strain is

```
ε(y,z) = e + (y²+z²) θ_x²/2.
```

With a prescribed reference tension N(x), the axial/elastic energy density,
after the axial dead-load work is integrated by parts, is

```
EA e²/2 + EIp e θ_x²/2 + EF4 θ_x⁴/8
  + GJ θ_x²/2 - N e.
```

Pointwise minimization over e gives

```
e = N/(EA) - Ip θ_x²/(2A).
```

After elimination, the angle-dependent energy is

```
(GJ + N Ip/A) θ_x²/2 + E(F4-Ip²/A) θ_x⁴/8.
```

For a solid rectangle, direct exact integration gives
`F4-Ip²/A = A(c⁴+t⁴)/180 >0`. The torsional moment is therefore
`M=(GJ+N Ip/A)θ_x + E(F4-Ip²/A)θ_x³/2`. The finite rectangular integral is
used alongside the admitted parent J interval; the thin-strip approximation
to J is not substituted. The inherited source geometry is not new metrology.

The prescribed load is
`N(x)=ρAΩ²[(r0+L)²-(r0+x)²]/2`. It uses undeformed radii and is held fixed
when varying u and θ. It is a reference dead-load approximation to rotation,
not the self-consistent load `ρAΩ²(r0+x+u)`. The eliminated axial displacement
has **zero retained inertia**. Its time-dependent kinetic energy is suppressed;
a finite-mass axial spectrum is not derived. This is the quasistatic axial
limit, not a complete axial/torsional rotor model.

Add the parent's section-orientation potential `ρΩ²ΔI sin²θ/2` and retain only
torsional inertia `ρIp θ_t²/2`. With s=x/L, define

```
η = ρΩ²ΔI L²/(GJ),  a(s)=1+N(s)Ip/(AGJ),
b = E(F4-Ip²/A)/(2GJ L²),  scale=GJ/(ρIp L²).
```

The dimensionless energy is
`∫[a θ'²/2+b θ'⁴/4+η sin²θ/2]ds`. Equilibrium and boundary conditions are

```
(a θ' + b θ'³)' = η sin(2θ)/2,
θ(0)=β,  (a θ'+b θ'³)(1)=0.
```

The first-frequency operator after quasistatic elimination is

```
Hφ = -(K φ')' + Vφ,
K=a+3bθ'², V=ηcos(2θ), φ(0)=0, φ'(1)=0,
ω²=scale*λ1, f=ω/(2π).
```

The derivative K' is retained in Hφ; omitting it would change the operator.
The new tension makes root radius relevant, unlike the isolated orientation
potential. At Ω=0, constant equilibrium and the stationary torsional frequency
are recovered. At β=0 or π/2, equilibrium is still constant, but K=a(s) varies
under rotation; the parent's constant-potential frequency identities no longer
apply. All parent results remain unchanged in their original model.

## Continuous equilibrium enclosure

Let h_s(q) invert `a(s)z+bz³=q`. Since a>=1 and b>=0, the derivative of this
law is at least a. Any numerical guess z0 has the rigorous inverse enclosure
`|z0-h_s(q)| <= |a z0+b z0³-q|/a_min`. A shared numerical inverse is only a
guess generator; its residual is enclosed rather than assumed zero.

The equilibrium map is
`Tθ(s)=β+∫0^s h_t(-η∫t^1 sin(2θ(v))dv/2)dt`. Its sup-norm Lipschitz
factor is at most η/2. For η<2 there is a unique continuous fixed point.
The reduced energy is coercive and its second variation is bounded below by
`∫u'²-η∫u² >= (π²/4-η)∫u²>0`. The fixed point is its unique global minimizer.
No conclusion is claimed outside the registered contraction domain.

For a saved piecewise-linear candidate p, its sine is integrated exactly on
each cell using endpoint cosine differences, with a constant-slope-zero branch.
The proof bounds T(p) at nodes by composite midpoint integration on a refining
grid. For Q=η_max/2 and M=max|p'|, define bounds A1>=|a'|, A2>=|a''| and

```
Z1 = η_max/2 + A1 Q,
Z2 = η_max M + A2 Q + 2 A1 Z1 + 6 b_max Q Z1².
```

Implicit differentiation of `a z+bz³=q_p` gives |z'|<=Z1 and |z''|<=Z2
inside each candidate cell. For integration step k and profile step h, midpoint
error is at most Z2*k²/24 and interpolation error at most Z1*h²/8.
If r is the maximum enclosed nodal residual, then

```
||p-θ||∞ <= (r + Z2*k²/24 + Z1*h²/8)/(1-η_max/2).
```

Root rounding and finite iteration remain in r. The integration grid aligns
with candidate breakpoints, so no smoothness across a midpoint cell is assumed.
Constant-angle/zero-spin equilibria use exact model identities. A separately
integrated initial-flux BVP is a numerical control, not an error certificate.

## Gradient, stiffness and spectral bounds

If the profile error is d, the exact static flux differs from the candidate
flux at s by at most `η_max*d*(1-s)`. The monotone inverse therefore encloses
θ' directly; differentiating p is not used as a bound on the exact derivative.
The static equation then encloses θ'', K and K' at integration midpoints.

For global derivative bounds, put Z=η_max/2 and

```
T2=η_max/2+A1 Z,
K1=A1+6b_max Z T2,
T3=η_max Z+A2 Z+(K1+A1)T2,
K2=A2+6b_max(T2²+Z T3),
K0=max(a)+3b_max Z²,
V1=2η_max Z, V2=4η_max Z²+2η_max T2.
```

These bound |θ'|,|θ''|,|θ'''|,|K'|,|K''|,K,|V'|,|V''| as applicable.
Take a nonzero three-sine trial `φ=Σ c_j sin(k_j s)`, with
`k_j=(2j+1)π/2`. Its squared norm is the exact rational `Σc_j²/2`.
The coefficients come from the primary numerical eigenvector; they are not
assumed to be exact eigenvector coordinates. The boundary conditions hold
identically. Odd-harmonic identities reuse the parent's bounded trigonometry.

Let Sj=Σ|c_i|k_i^j. A bound for the second derivative of the energy integrand
`Kφ'²+Vφ²` is

```
K2 S1² + 4K1 S1 S2 + 2K0(S2²+S1 S3)
  + V2 S0² + 4V1 S0 S1 + 2η_max(S1²+S0 S2).
```

This supplies an outward midpoint bound for the Rayleigh quotient R.
For any saved rational spectral anchor λ*, the residual is
`g=-Kφ''-K'φ'+(V-λ*)φ`. After separating the exact unit-rigidity part,

```
|g'| <= (K0-1)S3+2K1S2+K2S1+V1S0+η_max S1
         +Σ|c_i||k_i²-λ*|k_i.
```

Each midpoint residual plus this cell-radius allowance encloses its full-cell
absolute value. Positive sums give `D>=||g||²/||φ||²`. The variance about R is
at most D, even when λ* is inaccurate. Since K>=1 and V>=-η_max,
`λ2>=9π²/4-η_max=B`. For R<B, the [parent Temple argument](../spinning-torsion-v1/reference.md)
therefore gives `R-D/(B-R)<=λ1<=R`. Min-max bounds provide an additional
intersection. Mathematical positivity concerns this retained torsional
coordinate; it does not establish rotor stability or physical accuracy.

## Small-strain admission is a separate question

The eliminated fiber strain is
`ε=N/(EA)+(r²-Ip/A)θ_s'²/(2L²)`, where `0<=r²<=(c²+t²)/4`.
The root-corner strain is at least N(0)/(EA). Combining this witness with a
global absolute-strain bound yields PASS, FAIL or INDETERMINATE against the
inherited **authored** 0.005 threshold. Average tip extension is not a substitute
for peak local strain. The exact preload contribution to ΔL/L is
`[Ω²L²/(2E/ρ)]*(r0/L+2/3)`; the nonnegative twist correction is bounded separately.
The screen is not a yield criterion, material allowable or safety margin.

All 36 source conditions and earlier outputs were exposed. Comparisons use
pinned parent enclosures, not newly executed baseline data. The inherited
directed scalar kernel, parent J and the new derivation remain trusted.
There is no independent formal checker, parameter identification, measured
calibration or physical confidence interval. Load feedback, axial inertia,
warping restraints/inertia, flap/lag/gyroscopic coupling, root compliance,
aerodynamics, damping, strength/fatigue and operation remain unresolved.
