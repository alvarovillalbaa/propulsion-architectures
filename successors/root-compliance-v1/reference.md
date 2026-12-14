# A finite torsional root spring

The parent stationary observable assumes a uniform, nonrotating Saint-Venant
rod with rigidity D=GJ, polar mass per length m=ρIp, span L, fixed root angle
and free tip torque. We change only the root to a positive massless spring K.
The energy is `integral(D*theta_x²)/2 + K*theta(0)²/2`; kinetic energy is
`integral(m*theta_t²)/2`. Variation gives

```
D*theta_xx = m*theta_tt
D*theta_x(0) = K*theta(0),    theta_x(L)=0.
phi(x) = cos(z*(1-x/L))
kappa = K*L/D = z*tan(z),     0 < z < pi/2
omega1 = z/L*sqrt(D/m).
```

The root is unique because `z*sin(z)-kappa*cos(z)` increases strictly on this
interval, starts negative and ends positive. A free root has a zero rigid mode
as a separate limit; it is not accepted as a positive spring. The perfect
clamp is the kappa→infinity limit, represented symbolically rather than by an
arbitrarily large finite number.

Research context: the [NASA TM-X-73112 abstract](https://ntrs.nasa.gov/citations/19760019064)
describes use of a torsional root spring for pitch-link flexibility in a much
more complete rotor model. Only metadata and abstract were read, not that
report's equations. Selected definitions and equation (41) of
[Vibrational Response of a Continuous System](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105)
give a free-end torsion-bar spring relation including attached mass. Its
massless reflected-coordinate limit agrees with the equation derived here.
No tables, measurements, damping results or full-paper validation are imported.

## Forward bias and an inverse ambiguity family

For fixed true G, density and section, the frequency relative to a perfect clamp
is `r=2z/pi`. Inverting that reduced frequency with a clamped formula gives
`G_apparent/G_true=r²`. If E is independently fixed and isotropy is assumed,
`nu_apparent=(1+nu_true)/r²-1`; an apparent nu outside (-1,1/2) flags failure of
that interpretation, not an exotic identified material.

A different calculation holds the parent's clamped frequency fixed. Every
positive kappa gives an alternative `G_required/G_parent=1/r²`, with
`K=kappa*G_required*J/L`. At fixed parent E, the corresponding Poisson ratio
is `nu_required=(1+nu_parent)*r²-1`. This exact model family demonstrates that
one torsional frequency cannot determine both material and support stiffness.
The two Poisson formulas describe different experiments and are not mixed.
The parent's three authored nu values are cases, not an empirical prior interval.

For a desired relative frequency bias at most e, monotonicity gives
`kappa >= z_e*tan(z_e)`, `z_e=(pi/2)*(1-e)`. For relative apparent-G bias at
most e, replace `(1-e)` by `sqrt(1-e)`. These are continuous conditional
thresholds, not merely sampled support values or approved fixture requirements.

The earlier torsion study already includes authored log-Q nuisance budgets
0, 0.001 and 0.01. Root flexibility supplies the explicit factor
`Q_effective/Q=r²`, hence shift `ln(r²)`. We compare that shift with all three
budgets rather than pretending the parent ignored every support error. For a
positive log-Q budget g, its continuous threshold uses `z=(pi/2)*exp(-g/2)`.
These budgets have no demonstrated physical coverage. Decimal log/exp neighbor
bounds retain their standard-library rounding assumptions.

## What a static reading could add

Under a static tip torque, total compliance is `C=L/D+1/K`. If the polar
mass inertia `m*L` is known independently, the prospective combination

```
S = omega1²*C*m*L = z²*(1+1/kappa) = z²+z*cot(z)
```

depends only on support ratio. Its derivative is
`2z+cot(z)-z*csc(z)²`; multiplying by sin(z)² gives
`(sin(2z)-2z*cos(2z))/2`, positive because the derivative of
`sin(x)-x*cos(x)` is `x*sin(x)>0` on (0,pi). Thus S increases from 1 to pi²/4.
An exact frequency/compliance pair and known m,L identify z, then D and K
within this model. Unknown inertia, geometry, warping or support dynamics can
restore ambiguity. These new readings are generated from the same coefficients;
they are not independent measured validation.

Structural uniqueness does not imply useful accuracy. We report
`d ln(kappa)/d ln(S) = (S/kappa)*(tan(z)+z*sec(z)²)/S'(z)`.
This diverges in both very soft and nearly clamped limits. No confidence
interval or calibrated identification follows from a well-resolved forward root.

## Numerical checks and scope

The primary reuses the pinned directed Decimal60 interval kernel and bounded
Taylor sine/cosine from an earlier owner study. Exact Machin remainders bound
pi. Signed interval evaluations bracket the unique z to width at most 1e-30;
all derived displays retain endpoints. Existing J and frequency enclosures from
the parent's 128-term stationary calculation remain enclosures, not point data.

The independent model uses linear torsion finite elements, consistent mass,
a root spring and a natural free tip on 32/64/128/256 elements. A binary64
tridiagonal eigenvalue search proposes a width-2e-9 eigenvalue bracket. Exact
rational LDL inertia at both endpoints must certify counts zero and one.
The trial phi=x/L gives a first eigenvalue upper bound of 3 in dimensionless
coordinates. Nested conforming spaces give variational upper bounds; the
256-element certified upper frequency must be within 1e-5 relative of the
continuum lower bound. Independent static elimination must reproduce
`1+1/kappa` exactly. A separate float inverse of S is a code roundtrip only.

All checks concern a one-dimensional stationary uniform rod. They exclude root
mass, damping, restrained warping, warping inertia, spin, centrifugal loads,
flap/lag/gyroscopic coupling, thermal gradients and local attachment stresses.
No previous spinning-mode or energy-chain outcome is replaced. Qualified
strength, fatigue, actual fixture/material metrology and rotor validity remain open.

