# Primary-source and parameterization audit

Inspected 2026-11-16. This successor adds an authored one-dimensional mechanics
model, not a measured propeller dataset or a newly qualified material card.

- [NACA-TN-238 (1926), NTRS record](https://ntrs.nasa.gov/citations/19930081038)
  identifies Fred E. Weick's approximate propeller-strength treatment and marks
  the report as a US Government work with public use permitted. PDF pp4–7 describe
  outboard centrifugal-force, shear and bending-moment integrations. Historical
  weight/gravity notation is converted conceptually to `dm * omega^2 * r`; no
  numerical airfoil, strength or material table is transcribed from that report.
  Its aerodynamic and gyroscopic simplifications do not qualify this new blade.
- [MIT, Deflections due to Bending](https://ocw.mit.edu/courses/1-050-solid-mechanics-fall-2004/f9a4d5764b9b0f51ffaacbdf69f7aed8_emech10_04.pdf),
  PDF pp1–2, supports small-rotation moment/curvature integration. The positive
  segment recurrences and equal-total-load fixtures here are independently
  derived polynomial integrations. [MIT beam stresses](https://web.mit.edu/emech/admin/OldFiles/dontindex-build/full-text/emechbk_7.pdf)
  supports the nominal rectangular-section relations already implemented by the
  pinned earlier successor. No course PDF, figures or prose blocks are copied.
- [The NASA 6061-T6 adapter](../nasa6061-reference-v1/README.md) owns the existing
  Table1 transcription, source-PDF hash, English-unit conversions and explicit
  interpolation limits. This consumer recomputes that exact pinned producer's
  density/stiffness, under a fully specified numerical context. Its strength
  unknowns remain unchanged; source precision is not an uncertainty bound.
- [UIUC's Propeller Database](https://m-selig.ae.illinois.edu/props/propDB.html)
  and [Volume1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
  were considered for a separate measured aerodynamic extension. They describe
  thrust/torque-derived coefficient measurements, static sweeps and corrected
  online data that supersede older thesis tables. Coefficients alone do not
  provide this model's spanwise force distribution, section mechanics or material
  qualification. No UIUC data file/geometry, figure or database archive is imported
  here. The inspected pages did not supply an explicit redistribution license;
  this observation is not a claim that factual analysis is prohibited or that
  no usable data exists. Exact run identity, metrology/conditions, applicable
  geometry, rights and a separate prediction question remain to be bound.

NTRS PDF text extraction was inspected; a requested screenshot of PDF p5 returned
a cache-miss error, so no new visual transcription audit is claimed. The model
uses independently stated force balance and beam equations, without digitizing
historical graphs or copying measured values. No source download is committed.

The present gap closed is distributed-load/section nominal mechanics. The new
calculations neither confirm the old shaft sizing study nor solve real blade
aerodynamics, centrifugal stiffening, torsion or material failure. Prescribed
loads are authored scenarios; none is relabeled as an observed campaign or
independent material specimen.
