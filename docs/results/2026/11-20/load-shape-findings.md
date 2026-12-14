# Force and root moment leave a sharp load-shape ambiguity

2026-11-20. Owner: AE03. Version `ae03/load-shape-bounds/1.0.0`.

The [successor](../../../../successors/load-shape-bounds-v1/README.md) derives
sharp tip-displacement bounds over every nonnegative distributed load with
fixed force and root moment in the existing unprestressed linear beam model.
It adds a complete feasibility criterion and attained extremizers under an
authored load-density cap. No load-shape search grid is used.

With cap c, ell=F/c and centroid mu=M/F, feasibility is exactly
ell<=L and ell/2<=mu<=L-ell/2. A central band at density c minimizes displacement;
two endpoint bands maximize it. The [secant proof](../../../../successors/load-shape-bounds-v1/derivation.md)
applies to all permitted load densities, including discontinuous ones. Without a
finite cap, point-force relaxed measures give sharp limits that ordinary
densities approach but do not attain. The fixed parent body load is preserved.

All eight original authored cases and five cap labels remain: **40 slots**.
There are 19 distinct attained pairs, seven unique positive-load shapes, seven
unattained uncapped limit pairs, five zero-aerodynamic-load cases and two
cap/moment incompatibilities. The two refusals are the triangular-centroid cases
at a cap equal to mean load. All three original outside-domain labels remain.
Those labels describe the original source profiles; no new extrema are promoted
to a physically valid small-deformation domain.

The uncapped limits below are bounds of the written operator. Each printed
endpoint is enclosed by its displayed interval in mm; this rounding is not
measurement uncertainty. The third case remains outside the parent's domain.

| Authored case | Lower limit (mm) | Upper limit (mm) | Aero upper/lower |
|---|---|---|---|
| uniform | [9.416852, 9.416853] | [15.066964, 15.066965] | 8/5 |
| outward_triangular | [15.625000, 15.625001] | [20.089285, 20.089286] | 9/7 |
| thin_outer_half, outside domain | [9.416852, 9.416853] | [133.719308, 133.719309] | 71/5 |
| nasa_uniform | [9.524020, 9.524021] | [15.238433, 15.238434] | 8/5 |
| nasa_triangular | [15.802819, 15.802820] | [20.317911, 20.317912] | 9/7 |
| nasa_inertial_only | [1.664038, 1.664039] | [1.664038, 1.664039] | zero aero load |
| outside_slenderness | [1.883370, 1.883371] | [3.013392, 3.013393] | 8/5 |
| outside_small_deformation | [6591.796874, 6591.796875] | [10546.874999, 10546.875000] | 8/5 |

In the prismatic mid-centroid example, the ratio is exactly 1.6. The thin outer
half makes it exactly 14.2. Neither is a material ranking or physical rotor
prediction. A source shape that exceeds an authored finite cap is explicitly
outside that new class even when its force/moment pair is feasible. Caps and
moment information here are authored mathematical constraints, not observations.

Verification:

- 20 T1/T2 controls per existing Python 3.11.16 and 3.12.14 runtime.
- Four exact study/audit replays across the two runtimes.
- Separate Decimal-token parsing and force/moment/curvature recurrence checks
  all 40 slots, 300 integration cells, 152 displacement endpoints, 36 cubic
  identity points and 21 finite-density approaches with quantitative bounds.
  The audit imports neither the primary model nor its source parser; written
  theory and source are shared. No formal proof checker is claimed.
- Twelve complete-report mutations refused; 48 CSV rows and 616 cells read back.
- Six derived FND artifacts pass units/payload/producer checks and 18 tamper
  refusals. No measured dataset or physical component is issued.
- Ten native commands pass: 28 units per runtime, 3,536 pilot/main sizing ledgers,
  30,400 Decimal interval diagnostics, exact analysis/export checks, 45 FND
  envelopes and the unchanged eight-case spanwise diagnostic.

The [freeze](../../../../successors/load-shape-bounds-v1/freeze.json) SHA256 is
`a0dc95de17fa547ed58e394e0920425b3b276d8aad35ade0a1fd7c730dc718ee`.
The [study](../../../../successors/load-shape-bounds-v1/results/study.json) SHA256 is
`5b0a3c861d3594f9874c04ed3e13ece27a0be2bbd108a54f2b0ddb797ea1ff87`.
The [audit](../../../../successors/load-shape-bounds-v1/results/audit.json) SHA256 is
`25b2f3db86a8b0ac7f1ce26969d3b46e9debbbb54470b75f073260f24570c024`.
The [owner verification](load-shape-verification.json) and
[workspace verification](../../../../../docs/results/2026/11-20/load-shape-verification.json)
bind the older portfolio and preserve previous outcomes/failures.

Next: independently supported radial load information or load-density caps,
authenticated geometry/material properties and a separately derived rotating
operator before actual propeller response or material qualification. Partial
NASA stiffness is an exact serialized reference value in this calculation,
without calibrated specimen uncertainty or strength. Centrifugal stiffening,
shear, dynamics, torsion, aeroelastic feedback, concentrations and fatigue remain
outside. No native/consumer admission, hardware, operating authority,
publication or recovered-laptop merge occurred. Source export/fresh installation
remain storage-gated. The full portfolio goal stays active.
