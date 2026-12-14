# Spinning-beam load-shape and speed order

Version `ae03/spin-load-order/1.0.0`, 2026-11-20.

The [derivation](derivation.md) extends the prior load-shape theorem to the
existing static centrifugal beam operator. With continuous nonnegative
nonincreasing axial tension and positive piecewise EI, the unit tip influence
remains strictly convex. The finite-cap central/outer-band extrema and uncapped
relaxed density limits therefore preserve their **load shapes** at every finite
real angular speed. This stage does not evaluate new spinning optimal values.

For any ordered nonnegative tension, the same fixed nonnegative transverse load
also has pointwise decreasing slope/deflection and decreasing root bending
reaction. This is stronger than the parent's load-work comparison and still
orders neither interior stress nor total axial-plus-bending stress. An exact
ordinary-density counterexample shows that nonnegative tension alone cannot
guarantee the convex-influence statement; increasing tension can break it.

The [protocol](protocol.json) retains all eight authored source cases and 40
load-class statuses. It reuses six existing continuum references for 786
interval-order consequences. These source-node comparisons illustrate the
written continuous proof; they do not prove it or supply new measurements,
continuum solves, physical qualification or independent confirmation.

See [study](results/study.json), [audit](results/audit.json),
[findings](../../docs/results/2026/11-20/spin-load-findings.md) and
[verification](../../docs/results/2026/11-20/spin-load-verification.json).

```sh
python3 -B -m unittest discover -s successors/spin-load-order-v1/tests/unit
python3 -B successors/spin-load-order-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/spin-load-order-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Pins are recorded in the owner verification. Existing standard-library runtimes
only; no source download or installation. All old sources, first outcomes,
failures and three outside-domain cases remain unchanged. Actual radial loads,
geometry/material metrology, aerodynamic feedback, strength, fatigue and rotor
qualification remain open. No native or consumer admission, hardware,
publication, operating authority or recovered-laptop merge. Source export/fresh
installation remain storage-gated.
