# Torsional root compliance and material information

This AE-03 successor replaces the perfect root clamp in the separate stationary
torsion observable with a finite, massless rotational spring. It asks whether
root flexibility can be mistaken for material stiffness, and what a prospective
static tip-compliance reading would add under known geometry and polar inertia.

The [protocol](protocol.json) freezes seven authored support ratios, the three
existing Poisson-ratio cases, a perfect-clamp control, eight bias thresholds and
four independent finite-element meshes. The [derivation](reference.md) defines
the boundary, identifiability and conditioning limits. The
[source audit](source-audit.json) records exactly which external sections were read.

All observations remain model-designed quantities on exposed source inputs.
No support stiffness, material property, confidence interval or rotor performance
is measured or qualified. Existing spinning, prestressed, axial and energy-chain
studies remain unchanged. Standard-library Python 3.11+ only; `experiment.py seal`
precedes exclusive first capture. Capture/audit/replay require external hashes.

