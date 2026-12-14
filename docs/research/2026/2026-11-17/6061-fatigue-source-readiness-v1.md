# 6061 fatigue-source readiness

Inspected: 2026-11-17. Read-only assessment; no material fit, new experiment,
blade calibration or fatigue-life calculation was performed. The next selected
implementation is the separately scoped finite-temperature/pressure chemistry
exchange. This note preserves a candidate for later materials work.

## Primary candidate and inspected locations

[NASA/TP-20260001601, March 2026: *Fatigue Life of Flow-Formed Aluminum 2195
and 6061 Alloys*](https://ntrs.nasa.gov/citations/20260001601) has public
distribution and the metadata reuse notice “Public Use Permitted.” The
[29-page report](https://ntrs.nasa.gov/api/citations/20260001601/downloads/NASA-TP-20260001601.pdf)
was inspected through its extracted PDF text; no independent visual/double
transcription audit is claimed.

- Section 2.1, printed pp2–3 (PDF pp9–10), identifies the flow-formed 6061
  cylinder and T6 treatment context.
- Section 2.3 and Table 1, printed pp4–5 (PDF pp11–12), give coupon preparation,
  loading and planned groups: wire-EDM extraction, 1200-grit polishing, R=0.1,
  5 Hz, 70°F, and ten specimens in each orientation.
- Appendix A, Table 2, printed pp21–22 (PDF pp28–29), tabulates ten axial and
  eight circumferential 6061 stress/cycle pairs. Its runout footnote also applies
  to starred rows elsewhere in the table; no 6061 row is marked with that star.
- Section 3.2 and Figure 8, printed pp8–9 (PDF pp15–16), describe the fitted
  stress-life comparison and separate literature-derived wrought reference.

The planned 20 versus tabulated 18 is unresolved. The two unreported outcomes
must not become invented failures, runouts, exclusions or specimen identities.
The methods/Table 1 refer to mean stress, while Table 2 and Figure 8 label the
quantity generically as stress. Its maximum/mean/amplitude basis remains
unresolved for reuse; R alone does not justify silently choosing one.

## Scientific readiness and existing-model mismatch

A later exploratory analysis could test reconstruction of the published pooled
fit and sensitivity to orientation using the reported rows. It must retain the
planned denominator, distinguish observed records from unreported outcomes,
resolve the stress definition, and freeze source transcription and analysis
choices before calculation. The exposed campaign is not a new confirmation
sample, and its two orientations are not independent material lots.

The current [NASA-CR-144074 partial adapter](../../../../successors/nasa6061-reference-v1/README.md)
uses a 1974 welding study's existing-property table for density and stiffness.
It supplies no qualified product form, direction, lot, strength allowable or
fatigue curve. The 2026 flow-formed coupon campaign is a different source and
material condition; matching the alloy/temper name cannot merge their evidence.

The [spanwise model](../../../../successors/spanwise-blade-v1/README.md) and
[signed-history producer](../../../../successors/blade-stress-history-v1/README.md)
use prescribed nominal loads. The AE05 cycle consumer also lacks matched rotor
form, surface condition, mean-stress basis, loading spectrum, local notch and
dynamic validation. Published coupon observations therefore cannot populate a
blade allowable, Miner-damage or remaining-life field. Those remain unknown.

The chemistry slice has a more complete ready input/control-volume boundary;
this candidate's source ambiguities should be closed before absolute fatigue
transfer. That is a priority decision, not evidence that materials work is
complete or that the published measurements are invalid.

## Retrieval limit retained

The metadata for [NASA document 19810020903, *Development of High-Speed
Balancing Technology*](https://ntrs.nasa.gov/citations/19810020903) was accessible.
Its [PDF](https://ntrs.nasa.gov/api/citations/19810020903/downloads/19810020903.pdf)
fetch was refused by the browsing tool: content length 14,324,898 bytes was too
large. Search snippets are not a completed source-table audit, so no fatigue
values from that candidate were admitted. No PDF, figure, source archive,
dependency or environment was copied into the workspace; no main study ran.
