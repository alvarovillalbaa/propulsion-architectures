# Flexible root joints reduce the rigidity margin for flap-mode order

For the three moment-matched blade profiles, the modeled 28 N·m/rad
joint preserves strict first-flap order through **±0.20401%** of
independent pointwise bending-rigidity variation at every common
speed from **0 to 3,000 rpm**. A strict reversal already exists at
**±0.20402%**. The clamped model's earlier bracket was
**±0.2805% to ±0.2806%**.
[Root-spring study](blade-root-spring-findings.md) ·
[Clamped rigidity study](blade-rigidity-tolerance-findings.md)

| Common physical root spring (N·m/rad) | All-speed tolerance certified (%) | Strict reversal at zero rpm (%) |
| ---: | ---: | ---: |
| 28 | ±0.20401 | ±0.20402 |
| 112 | ±0.21510 | ±0.21511 |
| 448 | ±0.23927 | ±0.23928 |
| 1,792 | ±0.26397 | ±0.26398 |
| 7,168 | ±0.27567 | ±0.27568 |

The smallest proven margin is about 27% below the clamped
margin. All five strict reversals occur between the uniform
mass profile at its upper rigidity corner and the complementary
profile at its lower corner. They share the same dimensioned
root spring. The upper endpoint is a strict failure and the
threshold between the endpoints remains unresolved.

The certification uses the continuum beam's mass, bending
and centrifugal contributions. Adjacent-order inequalities
cover the full speed interval. The audit reintegrates decisive
trials and their residuals on the density spans in a separate
local-coordinate representation.
[Spectral form bounds](https://arxiv.org/abs/math/0511408)

These are first-mode sensitivities for authored springs and mass
profiles. Measurements of attachments, material scatter, forced
response and qualification remain outside the evidence.
[Frozen method](../../../../successors/blade-compliant-rigidity-v1/README.md) ·
[Exact results](../../../../successors/blade-compliant-rigidity-v1/results/study.json) ·
[Verification](blade-compliant-rigidity-verification.json)
