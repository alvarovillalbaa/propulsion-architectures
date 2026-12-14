# Shared measurement dependencies in propeller coefficients

Last updated: 2026-11-21

This successor retains four primary methods/lineage sources and all nine
existing UIUC curves. It separates exact post-reduction sensitivity from
physical uncertainty of the experimental rig. Power derives from torque and
rotation;the coefficient factors therefore share inputs. Density and diameter
cancel from efficiency at fixed corrected velocity/thrust,while their effects
through the complete reduction remain unqualified.

Read the [protocol](protocol.json),[derivation](reference.md),
[source review](source-review.json),[source binding](source-binding.json),
[acquisition](source/acquisition.json) and [processing limits](source/processing.json).
The [freeze](freeze.json),[study](results/study.json),[audit](results/audit.json)
and [findings](../../docs/results/2026/11-21/measurement-dependencies-findings.md)
preserve all source rows,authored factor boxes and negative/static cases.

```sh
python3 -B -m unittest discover -s successors/measurement-dependencies-v1/tests
python3 -B successors/measurement-dependencies-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/measurement-dependencies-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

No calibrated error bar,independent observation,fixture re-correction,native
map change,material inference or physical performance is admitted.
