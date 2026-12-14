# Centrifugal stiffness changes compliance and nominal stress differently

The first [six-case study](../../../../successors/centrifugal-stiffening-v1/results/study.json)
completed all eighteen 16/32/64-element solves, with no primary numerical-gate
failures or outside-authored-domain mesh outcomes. The
[independent assessment](../../../../successors/centrifugal-stiffening-v1/results/independent.json)
passes all eighteen profiles and six comparisons with 22,141 checks and zero
errors. These are conditional static mechanics results for one hypothetical
straight blade, not measured propeller performance or qualified material strength.

The beam retains the parent's 0.45 m span, 0.05 m root radius, 0.04 m chord and
0.006 m thickness. Each load shape totals exactly 50 N per blade. The material
uses the frozen partial NASA density/modulus parameterization at 288.15 K,
including its authored interpolation and unqualified stock/uncertainty context.
Zero, parent 1500 RPM and twice-parent 3000 RPM are alternatives, not specimens.

| Prescribed load | RPM | Tip deflection, mm | Load-weighted work, J | Root bending magnitude, N m | Root axial force, N | Positive root normal stress, MPa |
|---|---:|---:|---:|---:|---:|---:|
| Uniform | 0 | 11.429 | 0.22858 | 11.250 | 0 | 46.875 |
| Uniform | 1500 | 4.606 | 0.09650 | 6.109 | 1975.90 | 33.687 |
| Uniform | 3000 | 1.647 | 0.03723 | 3.465 | 7903.59 | 47.368 |
| Outward triangular | 0 | 16.762 | 0.47892 | 15.000 | 0 | 62.500 |
| Outward triangular | 1500 | 6.771 | 0.19773 | 7.619 | 1975.90 | 39.977 |
| Outward triangular | 3000 | 2.428 | 0.07348 | 4.005 | 7903.59 | 49.617 |

Displayed values are rounded independent continuum references. Their narrow
numerical intervals do not describe material variability or physical model
error. Root bending magnitude is positive here; the stored support reaction
has the opposite sign. Stress is the positive root surface's longitudinal
normal stress, not a qualified allowable or a global von Mises maximum.

Adding positive geometric stiffness reduces load-weighted compliance for the
same prescribed load. The [reference derivation](../../../../successors/centrifugal-stiffening-v1/reference.md)
establishes that direction analytically, and every registered speed/mesh
comparison preserves it. At 3000 RPM, tip deflection falls by 85.59% for the
uniform load and 85.52% for the triangular load; load-weighted work falls by
83.71% and 84.66%, respectively. Work here belongs to the static transverse
problem and incremental effective potential. It is not shaft-power saving,
propeller efficiency, spin-up work or a complete rotor-energy balance.

Lower deflection does not guarantee lower normal stress. A
[post-capture descriptive interval analysis](centrifugal-stiffening-derived-comparisons.json)
uses all six retained cases without new solver calls. For the uniform load,
the bounded continuum root stress at 3000 RPM is **1.0521% higher** than at
zero RPM while tip deflection is strictly lower. This root-point contrast
includes axial tension plus bending; it does not assume that the root is the
global maximum. Both shapes also show higher root stress at 3000 than at
1500 RPM. No material-life or strength conclusion follows.

The root bending balance includes the integrated centrifugal restoring moment.
Keeping the old unstiffened load moment unchanged would violate that balance.
FE support-reaction moments and raw element curvature moments are retained
separately. The latter have two interface traces and finite mesh error; weak
natural boundary conditions do not make raw tip curvature exactly zero.

The independent solver uses exact-rational Volterra/Picard polynomials and
factorial/geometric remainder bounds, rather than a second FE solve. Required
orders are 1, 24 and 32 at increasing speed for each load shape. Earlier
insufficient orders remain in the report. The largest normalized reference
certificate is about 1.834e-31. This is a numerical enclosure for the fixed
mathematical inputs, not a physical uncertainty bound or formal proof build.

Finest-mesh maximum scaled discrepancies are 2.83e-10 for displacement,
5.11e-10 for slope, 7.88e-9 for root reaction moment, 2.53e-10 for energy and
1.17e-4 for one-sided curvature. Each passes the prospective field-specific
gate. Coarse-to-fine differences remain descriptors, not error certificates.
The two zero-speed source cases pass parent boundary-value parity at all three
meshes, retaining the explicitly declared rounded-parent/exact-50-N difference.

Verification evidence includes:

- [15 primary tests](centrifugal-stiffening-primary-development-v1.0.1.json),
  [14 driver checks](blade-stiffening-driver-checks.json), and
  [49 independent selfchecks](centrifugal-stiffening-independent-development.json).
- [1,849 final-source authored profile checks and eight forgery denials](centrifugal-stiffening-independent-authored-checks-v1.0.1.json),
  including truncation, case/source, energy, stress and domain metadata.
- Exact-byte [primary](centrifugal-stiffening-primary-replays.json) and
  [independent](centrifugal-stiffening-independent-replays.json) replays on
  Python 3.12.14 and 3.11.16. The derived interval analysis also replays exactly.
- [Original AE03 baseline](blade-stiffening-native-baseline.json): 28 units,
  3,536 original sizing ledgers, both replays/analyses, numerical diagnostics,
  comparison-only existing exports and released FND checks. No historical writer
  interception, archive extraction or code export was needed.

The [first-command record](centrifugal-stiffening-first-commands.json) preserves
both first captures and the envelope checks. FND validates the new payload and
three altered-envelope refusals in the existing Python 3.12 environment. The
optional adapter check on base Python 3.11 fails because `jsonschema` is absent;
that failure is retained, no dependency was installed, and no FND-on-3.11 pass
is claimed. FND envelope validation does not prove the mechanics. Artifact
replay compares parsed envelope fields and raw payload hashes, not byte-exact
envelope serialization.

All ten scientific sources were sealed before the first registered solve.
The first primary payload is 979,348 bytes, SHA256
`85df5f0cd3e9a675ff2901f5f0fea9e948458d050ca4e9c1c14e4f287fb71029`;
the first independent report is 490,690 bytes, SHA256
`ff4aa681496d02674722dff18b5905a30c1c82759804fd55328f5ecd55495dad`.
The source seal has raw SHA256
`2b81a2ae6928639bff3b3349ad85dd5aba363d17c57777a5812d3afbfe079fe5`.
Development failures and corrections remain visible in their versioned receipts;
no first scientific outcome or previous study was replaced.

Actual loads, axial-stretch updates, shear deformation, torsion, in-plane
coupling, vibration, source uncertainty, qualified stock/allowables, fatigue
and full rotor/aircraft validation remain open. Existing AE05 stress-history
exchanges retain their original unprestressed version; this study does not
silently change them. Source exports and fresh-install proof remain storage-
gated. All changes are local, with no publication or physical operation.

The [owning verification receipt](centrifugal-stiffening-v1-verification.json)
binds exact sources, first results, replay evidence and the explicit optional
environment limit. It keeps this computational result separate from the open
physical, installation and source-export gates.
