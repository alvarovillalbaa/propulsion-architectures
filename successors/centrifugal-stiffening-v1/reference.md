# Static centrifugal geometric stiffness

The source spanwise model computes centrifugal axial force in nominal stress
but integrates transverse compliance using the unprestressed curvature M/EI.
This successor changes that constitutive/equilibrium coupling explicitly while
preserving the old source and outcomes. Geometry and per-blade loads remain
authored. Density and modulus come from the source's partial NASA 6061-T6
parameterization at 288.15 K, including its authored interpolation and isotropic
consumer assumption. Their recorded decimal renderings do not gain physical
precision from the new arithmetic. No reported yield is an allowable here.

## Model and derivation

Let s measure distance from a clamped root of radius r0, with 0 <= s <= L.
For constant mass per length mu = rho*A and fixed angular speed Omega,

```
N(s) = integral_s^L mu*Omega^2*(r0+v) dv
     = mu*Omega^2*(L-s)*(2*r0+L+s)/2.
```

The factorized expression preserves the exact free-tip N(L) = 0 without a
numerical zero threshold. Set A = chord*thickness and I = chord*thickness^3/12.
The flap displacement w is normal to the rotation plane. A straight beam under
small slopes, axial strain and prescribed dead transverse load q has potential

```
Pi[w] = 1/2 integral_0^L [EI*(w'')^2 + N*(w')^2] ds
        - integral_0^L q*w ds.
```

The axial term follows from the centrifugal work associated with the
second-order radial shortening caused by transverse slope. For an out-of-plane
flap displacement there is no transverse centrifugal softening term. That
specialization must not be carried into in-plane lag, twist, pre-cone or
coupled rotating-beam dynamics.

Varying this functional gives our static specialization

```
(EI*w'')'' - (N*w')' = q
w(0) = w'(0) = 0
EI*w''(L) = 0
(EI*w'')'(L) - N(L)*w'(L) = 0.
```

The significant-axial-force approximation and moment-curvature relation are
described by [A. F. Bower, section 10.3.3](https://solidmechanics.org/Text/Chapter10_3/Chapter10_3.html).
The uncoupled bending energy and axial geometric-stiffness contribution appear
in [NASA CR-2379, Appendix A equation A1 and Appendix C equation C9](https://ntrs.nasa.gov/api/citations/19740009497/downloads/19740009497.pdf).
The report also treats coupled vibration, which this study does not solve.
Here the static load specialization, normalization, root-moment identity and
comparison proof are our derivations. Text/OCR was inspected; failed PDF
screenshots do not constitute a visual equation audit or new transcription of
the report's coefficients.

For theta = w' and Q(s) = integral_s^L q(v) dv, integrate free-tip generalized
shear once to obtain a second-order boundary problem:

```
EI*theta'' - N*theta = -Q
theta(0) = 0, theta'(L) = 0
w(s) = integral_0^s theta(v) dv.
```

Its root support force is minus the total prescribed force. Its nominal root
bending magnitude satisfies

```
M_root = integral_0^L s*q(s) ds - integral_0^L N(s)*theta(s) ds.
```

Keeping the old load moment unchanged after introducing geometric stiffness
would violate this balance. The FE support-reaction moment and the moment
computed from its endpoint curvature are separately reported: a finite cubic
approximation need not make them identical. The true continuum solution has
one moment, approached through refinement. Both element-side curvature limits
are retained at interfaces instead of silently smoothing them.
Natural conditions are encoded weakly in the FE energy. A raw cubic endpoint
curvature can have a nonzero tip value or a jump, even while the assembled
generalized free-DOF reactions meet their numerical equilibrium gate. These
approximation traces are not exact continuum tractions or rigorous stress bounds.

At zero RPM, uniform loading gives w_tip = F*L^3/(8*EI), theta_tip = F*L^2/(6*EI)
and M_root = F*L/2. For outward-triangular q(s) = 2*F*s/L^2, tip deflection is
22/15 times the uniform value and M_root = 2*F*L/3. Matching the frozen source
uses a declared numerical gate because its binary load endpoints are rounded;
the new force normalization is exactly 50 N, not a silent byte-identical input.

## Two computational routes

The primary uses t = s/L and u = w/L with cubic Hermite displacement/slope
degrees of freedom. Its dimensionless stiffness is

```
K_ij = integral_0^1 [H_i''*H_j'' + n(t)*H_i'*H_j'] dt
n(t) = lambda*[eta*(1-t)+(1-t^2)/2]
eta = r0/L, lambda = rho*A*Omega^2*L^4/(EI).
```

Load entries integrate the exact linear load polynomial; their scale is
F*L^2/(EI). All element polynomial integrals are analytic. Private Decimal50
arithmetic and a banded factorization avoid dense matrices and caller-context
changes. The 16/32/64-element meshes are nested. Full nodal displacement/slope,
both curvature/stress endpoint traces, internal bending/geometric energy,
load work, support reactions and extrema within each polynomial element remain
observable. Interior extrema matter: axial force plus signed surface bending
stress is quadratic, so endpoints alone need not bound it.

The independent solver does not assemble a finite-element matrix. It constructs
an exact-rational Volterra/Picard series for the normalized slope equation.
Two polynomial series represent the zero-slope particular solution and the
unit-root-slope homogeneous solution. The free-tip derivative determines their
combination. Factorial/geometric tail bounds and a positive homogeneous
denominator bound enclose the continuum solution. Candidate orders
16/24/32/40/48/64 are retained until the declared normalized certificate target
is met; exhaustion remains unresolved. Integration supplies displacement,
energy and the axial restoring moment independently of FE assembly.

The fixed finite decimal pi in the protocol defines the shared numerical RPM
conversion. Its digits and strict arithmetic bounds do not measure RPM,
material variability or physical model error.

## What the comparisons prove

For one fixed q, write the positive weak stiffness as A + Omega^2*G. Let
C = integral(q*w) be load-weighted compliance, expressed as work. Then

```
dC/d(Omega^2) = -integral_0^L [N(s)/Omega^2]*(w'(s))^2 ds <= 0
```

with the continuous zero-speed derivative defined by the coefficient G.
This proves nonincreasing load-weighted compliance for the stated model.
It does not prove that every displacement, curvature, stress, fatigue damage
or rotor performance quantity improves. Axial tension itself grows with speed.
Nested conforming FE spaces also give nondecreasing discrete compliance as the
space is enriched, with the continuum value as its variational limit.

For a solution, twice the quadratic bending-plus-geometric contribution equals
the transverse load work. The geometric term is an incremental effective
potential associated with the centrifugal preload; it is not a complete
material-strain or rotor-energy ledger. Initial axial strain energy, rotational
kinetic energy, spin-up work and upkeep resources are outside this static model.
The 1e-35 relative gate checks that discrete identity only. Continuum comparison
uses separate mesh-error gates and rigorous reference intervals. Scales are
F*L^3/EI for displacement, F*L^2/EI for slope, F*L/EI for curvature, F*L for root
moment and F^2*L^3/EI for energy. A tiny numerical interval is not a physical
uncertainty interval. Zero-force controls must produce exact zero response,
without undefined scaled ratios. Its centrifugal axial force and prestress
normal stress remain present at nonzero RPM even when transverse load is zero.

The source's slenderness, deflection, slope and normal-strain thresholds remain
authored approximation checks. FE extrema and refined reference comparisons
are conditional numerical assessments; they do not qualify the actual elastic
or strength domain of new stock. There is no qualified allowable, shear-lag,
stress concentration, fatigue law, aerodynamic equilibrium, damping, vibration
solution, full rotor assembly mass or operating authority. No new material
experiment, specimen population, independent holdout or aircraft validation is
claimed. The six cases are exploratory alternatives for one hypothetical blade.
