# Propeller and isotropic material screen v1

Last updated: 2026-11-16

This standalone successor adds geometry, rotation and nominal material mechanics
to AE-03. It combines ideal disk power with a uniform rectangular radial blade
model. It can reject an input against declared inequalities; it cannot establish
that a propeller geometry produces the requested thrust. The full frozen shaft
accounting model and earlier ramp-power successor retain their original behavior.

From the repository root, without installation:

```sh
PYTHONPATH=successors/propeller-material-v1/src python3.12 -m propeller_materials successors/propeller-material-v1/examples/screen.json
PYTHONPATH=successors/propeller-material-v1/src python3.12 -m unittest discover -s successors/propeller-material-v1/tests
python3.12 successors/propeller-material-v1/study.py --check
```

The Python API is `propeller_materials.screen(record)`. The example is a complete
input template with explicit SI units, geometry, required thrust, shaft power,
fluid assumptions, jointly specified isotropic properties, temperature domain,
criteria and provenance. Every returned record binds its input, model version
and implementation source. This is an offline read-only calculation.

## Ideal fluid boundary

For area `A=pi R²`, axial speed `V`, air density `rho` and positive induced speed
`vi`, momentum theory gives `T=2 rho A vi(V+vi)` and ideal fluid power
`P=T(V+vi)`. The solver uses a rationalized quadratic root to avoid cancellation
when thrust is small relative to forward flow. At hover, `vi=sqrt(T/(2 rho A))`.
These follow from [NASA's momentum derivation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/propeller-thrust/)
and [MIT's actuator disk treatment](https://web.mit.edu/16.unified/www/SPRING/propulsion/notes/node86.html).
Ideal power is an optimistic lower bound under steady incompressible axial flow.
Available power above it does not establish real thrust capability.

The full disk includes the inactive hub region. Swirl, profile drag, tip loss,
compressibility and installation losses are omitted; no finite-blade or airfoil
efficiency is inferred. Relative tip speed uses `sqrt((omega R)²+(V+vi)²)` with
no swirl. Sound speed is `sqrt(gamma Rgas Tair)`, following [NASA's ideal-gas
relation](https://www.grc.nasa.gov/WWW/BGH/sound.html). Rotational speed alone
would omit the axial component. A rotor's pitch, torque and aerodynamic load
distribution are unresolved; the requested thrust is supplied by the caller.

## Nominal blade mechanics

For `B` equal blades, root radius `r0`, span `L=R-r0`, rectangular chord `b` and
thickness `h`, the assumed transverse load is uniform: `q=T/(B L)`. This loading
is authored, not derived from disk radial loading. Section area is `b h` and
second moment is `I=b h³/12`. Root moment is `T L/(2 B)`, root shear `T/B`,
surface bending stress `M h/(2 I)` and maximum transverse shear `3 F/(2 b h)`.
See the [MIT beam stress treatment](https://web.mit.edu/emech/admin/OldFiles/dontindex-build/full-text/emechbk_7.pdf).

Integrating `dF=dm omega² r` over outboard blade mass gives constant-section
centrifugal root stress `rho_material omega² (R²-r0²)/2`, consistent with
[NACA-TN-238's blade-force derivation](https://ntrs.nasa.gov/citations/19930081038).
No local stress concentration or retention fitting is represented.

At normalized thickness coordinate `z=2y/h`, nominal normal stress is `a+bz`
and shear is `c(1-z²)`, where `a,b,c` are the centrifugal, surface bending and
maximum shear values above. The code maximizes
`von_Mises²=(a+bz)²+3 c²(1-z²)²` over the full section. Nonnegative `a,b,c`
place a maximum in `[0,1]`; endpoints and bracketed stationary cubic roots are
evaluated. Separate normal/shear checks alone would not prove a combined yield
criterion. Allowable nominal static stress is input yield strength divided by
the declared factor; it is not a sourced design allowable. The uniaxial-plus-shear
von Mises relation follows [MIT's yield treatment](https://ocw.mit.edu/courses/2-002-mechanics-and-materials-ii-spring-2004/c651b01cd3c37ab94e04003c17c30e93_lec11.pdf).

The unprestressed Euler-Bernoulli tip deflection is `q L⁴/(8 E I)`; see
[MIT's cantilever derivation, PDF p8](https://ocw.mit.edu/courses/1-050-solid-mechanics-fall-2004/f9a4d5764b9b0f51ffaacbdf69f7aed8_emech10_04.pdf).
It omits centrifugal stiffening, shear deflection and aeroelastic feedback.
Blade mass sums only the rectangular blade volumes and density. Assembly mass
is null: hub, retention, pitch system, motor and mounts remain excluded.

## Applicability and evidence

`passes_declared_screen` requires the supplied power, nominal stress and relative
tip Mach criteria to pass inside the declared model domain. `fails_declared_screen`
identifies a failed inequality within these assumptions. `outside_model_domain`
retains illustrative values but withholds that combined classification.
Temperature must lie in the material's common property domain. Blade material
temperature is assumed equal to fluid temperature; no blade heating or thermal
gradient model is present. The supported
low-Mach ceiling is at most 0.3, beam span/max(chord,thickness) must exceed the
declared minimum (at least 5), and nominal deflection/span must be below the
declared ceiling (at most 0.05). These are authored applicability choices, not
validated universal engineering limits. The example adopts stricter slenderness
10. Numeric bounds and unsupported material models fail explicitly.

No material-property dataset has been qualified. The two unnamed sensitivity
cards in the [54-case protocol](protocol.json) use jointly authored density,
modulus and yield values. [The census](results/census.json) retains every case;
there is no selected alloy, composite, empirical material ranking or independent
holdout. Material provenance and temperature-dependent allowable data remain
required for any stronger claim. Fatigue, damage, torsion, dynamics, vibration,
creep, anisotropy, manufacturing defects and physical tests are absent.

Cross-repository reuse should exchange this versioned record and source/input
hashes. AE-01/AE-02 must explicitly add missing assembly mass and their own
load/efficiency models before replacing legacy scalar propulsor assumptions.
AE-05's proxy lifetime cannot be inferred from this static stress calculation.
`physical_feasibility: not_established` and `flight_authority: none` are retained.

The retained census contains 20 cases passing the declared checks, 10 failing
them and 24 outside the model domain. These are deterministic hypothetical
cases, not material specimens. Ten numerical test methods check independent
Decimal/beam identities, full-section stress grids, limiting cases, malformed
inputs and hash binding. The [verification receipt](../../docs/results/2026/11-16/propeller-material-v1-verification.json)
also records preservation of all 3,536 original sizing ledgers and bindings.
