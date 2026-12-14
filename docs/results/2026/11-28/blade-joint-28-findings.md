# First-flap order with 1–2 ppm of root-joint stiffness scatter

At a nominal **28 N·m/rad** root spring, with pointwise differential
bending rigidity allowed to vary by **±0.2%**, the three blade profiles
retain their first-flap frequency order for independent joint stiffness
variation through **±1 ppm**. The certificate covers all common speeds
from 0 to 3,000 rpm and all common bending rigidity factors from 0.9 to
1.1. At **±2 ppm** there is a strict reversal between the uniform and
complement profiles at zero rpm and common rigidity factor 1.1.
[Shared-rigidity study](blade-shared-rigidity-findings.md)

| Joint stiffness band around 28 N·m/rad | Exact model result |
|---|---|
| ±1 ppm (±0.000028 N·m/rad) | Strict order over the full admitted range |
| ±2 ppm (±0.000056 N·m/rad) | Strict stationary reversal at the adverse corners |

The lower certificate reuses all 146 rectangles and both order pairs in
the preceding material-only cover. Local-coordinate integration checks
584 vertices with the perturbed spring and material rigidity in the
same stiffness form. The upper witness uses opposite constant material
and spring corners for the two blades. Its positive reversed gap is
verified with independent local integrals.
[Temple–Kato form inequality](https://arxiv.org/abs/math/0511408)

The targeted check was selected after a stationary search and a read-only
evaluation of the existing cover. It tightens the model interval without
altering the frozen five-spring study. Real material scatter and joint
stiffness distributions, nonlinear response and physical qualification
remain open.
[Continuous certificate](../../../../successors/blade-joint-scatter-v1/one-ppm/result.json) ·
[Stationary witness](../../../../successors/blade-joint-scatter-v1/one-ppm/reversal.json) ·
[Verification](blade-joint-28-verification.json)
