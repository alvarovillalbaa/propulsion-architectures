# Spanwise blade mechanics v1

This additive AE-03 successor asks how spanwise loading and section geometry
change nominal stress locations and unprestressed bending at a fixed total
transverse load. The existing prismatic propeller screen, material adapter,
ramp screen and frozen shaft studies retain their original semantics.

From the repository root, Python 3.11+ standard library only:

```sh
python3.12 -B successors/spanwise-blade-v1/study.py --input successors/spanwise-blade-v1/examples/beam.json
PYTHONPATH=successors/spanwise-blade-v1/src:successors/spanwise-blade-v1 python3.12 -B -m unittest discover -s successors/spanwise-blade-v1/tests
python3.12 -B successors/spanwise-blade-v1/study.py --check
python3.12 -B successors/spanwise-blade-v1/source_manifest.py --check
```

The public API is `spanwise_blade.evaluate(record)` with this directory's `src`
on `PYTHONPATH`. [The complete example](examples/beam.json) uses an authored
material and one segment. Geometry/loading provenance is always an authored
assumption. The CLI returns zero for a computed result, including an outside-domain
result; malformed, unsupported, noncontiguous or unresolved inputs are refused.
No installation, provider, dataset download or other repository is required.

## Boundary and inputs

One straight radial blade is clamped at its inner radius, with a force/moment-free
outer tip. Identical blades replicate its mass; all resultants and deflections
are per blade. Each of 1–64 contiguous segments has a constant rectangular chord,
thickness, density and modulus, with a linearly varying nonnegative prescribed
aerodynamic flap line load. Units are explicit SI, with rotation supplied in rpm.
An optional nonnegative `equivalent_transverse_acceleration_m_s2` adds
`rho_material * section_area * acceleration` to the line load. This is specified
static force per mass in the positive flap direction, not a transformation from
an aircraft acceleration history or a solution for gravity/inertial frames.

No thrust, airfoil, pitch or torque distribution is inferred. Positive flap load
is not proof of attainable thrust. There are no point loads, elastic joints,
torsion, gyroscopic loads, dynamics or aerodynamic feedback. A piecewise section
step is an idealization of nominal beam properties, not a modeled retention
fitting, manufactured taper joint or three-dimensional stress concentration.

## Equilibrium and compliance

For radius `r`, positive line load `q(r)`, section `A(r)` and density `rho_m(r)`:

```
N(r) = integral[r,R] rho_m(s) A(s) omega^2 s ds
V(r) = integral[r,R] q(s) ds
M(r) = integral[r,R] q(s) (s-r) ds
I = chord * thickness^3 / 12
theta'(r) = M(r)/(E(r) I(r));  y'(r) = theta(r)
```

The outboard centrifugal-force integration and cantilever load/shear/moment
construction follow [NACA-TN-238, PDF pp4–7](https://ntrs.nasa.gov/api/citations/19930081038/downloads/19930081038.pdf).
The small-rotation moment/curvature relation follows
[MIT's beam-deflection chapter, PDF pp1–2](https://ocw.mit.edu/courses/1-050-solid-mechanics-fall-2004/f9a4d5764b9b0f51ffaacbdf69f7aed8_emech10_04.pdf).
These are mathematical model sources, not material or rotor validation.

The implementation analytically integrates each linear-load/constant-property
segment. Let its length be `l`, endpoint loads `q0,q1`, and outer resultants
`N1,V1,M1`. The authored positive-form recurrences are:

```
N0 = N1 + rho_m A omega^2 l (r0+r1)/2
V0 = V1 + l(q0+q1)/2
M0 = M1 + V1 l + l^2(q0+2q1)/6
theta1 = theta0 + [M1 l + V1 l^2/2 + (q0+3q1)l^3/24]/(EI)
y1 = y0 + theta0 l + [M1 l^2/2 + V1 l^3/3 + (4q0+11q1)l^4/120]/(EI)
```

Thus equilibrium proceeds inward from the free tip, and slope/displacement
outward from the clamp. Slope and displacement remain continuous across stiffness
steps. This is **unprestressed Euler–Bernoulli compliance**: centrifugal force is
included in nominal normal stress, but its geometric stiffness is omitted from
deflection. No conservative bound on the actual rotating blade is claimed.

At every segment endpoint, `a=N/A`, `b=M h/(2I)`, `c=3V/(2A)`. The pinned prior
section solver maximizes `[(a+bz)^2+3c^2(1-z^2)^2]^(1/2)` over `z=2y/h`.
See the [prior model's beam/yield references](../propeller-material-v1/README.md).
All one-sided interface limits are returned: continuous `N,V,M` need not imply
continuous stress when area/inertia changes.

Inside each segment, `N'=-rho_m A omega^2 r`, `V'=-q`, `M'=-V` are nonpositive.
For nonnegative radius/load and constant positive section/material properties,
`a,b,c` are nonnegative and nonincreasing; the section maximum occurs on `z>=0`
and increases with each coefficient. Therefore the segment's inboard section
contains a maximum. This argument does not cover signed/reversing loads,
continuously varying sections within a segment, point forces or step concentrations.
Equal candidate locations are retained without claiming a unique hotspot; the
zero-load/zero-speed case explicitly reports an entirely zero-stress span.

## Materials and domain

Authored materials require a joint density/modulus and temperature domain. The
alternative declaration `{"material_id":"NASA6061","kind":"nasa6061_partial_reference"}`
resolves the [existing partial NASA reference](../nasa6061-reference-v1/README.md)
at the common specified material temperature. The producer code, parameter file
and section solver have pinned SHA-256 identities and are loaded from those exact
paths by compiling those hashed repository-owned source bytes, rather than
selecting timestamp-matched bytecode caches. The consumer runs the unchanged NASA producer under its recorded private
Decimal context; caller rounding/traps cannot change this result or caller state.
Input, consumer source and all pinned producer references bind every calculation.

NASA supplies report-based density and stiffness plus an authored interpolant,
not newly measured blade data. Its yield and qualified allowable remain null in
the consumed strength card; the displayed unqualified reference yield is never
used. All materials retain `strength_assessment: not_available`, including authored
cards. No actual elastic/yield range is qualified by providing an assumed modulus.

`computed_within_declared_1D_domain` means only that authored geometric criteria
hold: global span/max(section dimensions), maximum slope, deflection/span, and
maximum linearized normal strain `(a+b)/E`. The allowed ceilings are 0.1 rad,
0.05 span fraction and 0.01 normal strain; example criteria are stricter where
stated. These are applicability choices, not source-qualified allowable limits.
The strain check covers normal strain only. Shear strain, shear deflection,
Poisson effects, stress concentrations, fatigue and the real elastic-strength
domain remain unassessed. Outside-domain results retain illustrative values
without a strength/rotor pass. Assembly mass and physical feasibility remain unknown.

## Verification and first evidence

The [eight-case protocol](protocol.json) is exploratory authored sensitivity,
not an independent sample or measured performance study. All slots, including
outside-domain cases, are retained in the [first diagnostic](results/diagnostic.json).
Source freeze and first recording are exclusive; later corrections require a
successor. `--check` recomputes without rewriting. The
[source audit](source-audit.md) separates primary equations, report parameter
reuse and the measured-aerodynamic-data question that remains open.

Independent fixtures include uniform-load reduction, outward triangular loading
at equal total force (`4/3` root moment and `22/15` tip deflection), and a quarter-
thickness outer half with four times the root nominal bending stress and `79/16`
the uniform-beam tip deflection. An independent polynomial reciprocal-work value
is `13/180` in its manufactured unit example. Decimal mass/centroid balances,
both interface limits, dense thickness stress grids, subdivision invariance and
repeated-trapezoid spatial refinement check the implementation. The manufactured
unit example may deliberately lie outside the geometric domain; it is a numerical
identity check, not evidence of a practical blade.

Eighteen targeted test methods verify numerical behavior only. The
[source manifest](results/source-manifest.json) binds the exact current source,
producer and test closure without copying it. A fresh gitless/network-denied
export was **not run**: [Storage Guard failed](results/storage-gate.json), showing
3.6 GiB free against a 30.0 GiB reserve. The manifest check is hash verification,
not export execution. That verification remains pending capacity resolution;
an older export receipt does not cover these new files. No measurement uncertainty, empirical
calibration, aerodynamic capability, qualified material strength, service life,
flight or operating authority is established. The canonical
[verification receipt](../../docs/results/2026/11-16/spanwise-blade-v1-verification.json)
records the exact checks and preservation boundaries.
