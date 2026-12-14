# Common rigidity variation narrows the blade-to-blade tolerance

When common bending rigidity can vary by ±10%, the modeled
28 N·m/rad root joint keeps the three first-flap frequencies
strictly ordered up to **±0.2029%** independent blade-to-blade
rigidity variation at every speed from **0 to 3,000 rpm**.
A strict reversal occurs at **±0.2037%**. The independent-only
study at the nominal common rigidity certified **±0.20401%**.
[Independent-rigidity findings](../11-27/blade-compliant-rigidity-findings.md)

| Root stiffness (N·m/rad) | Certified at nominal common rigidity | Certified over ±10% common rigidity | Strict reversal with +10% common rigidity |
|---:|---:|---:|---:|
| 28 | ±0.20401% | ±0.2029% | ±0.2037% |
| 112 | ±0.21510% | ±0.2132% | ±0.2140% |
| 448 | ±0.23927% | ±0.2366% | ±0.2374% |
| 1,792 | ±0.26397% | ±0.2619% | ±0.2627% |
| 7,168 | ±0.27567% | ±0.2745% | ±0.2753% |

All five strict reversal witnesses occur at zero rpm. Each
reverses the uniform and complementary profiles, with the
uniform profile at the upper differential rigidity corner and
the complement at the lower corner. The shared factor is 1.1
in each witness. Each bracket leaves 8 parts per million of
relative rigidity between the certified cover and strict
failure. The 448 N·m/rad spring has the largest proven loss of
tolerance relative to the nominal common-rigidity control, at
least 18.7 parts per million.

The calculation retains the dimensioned rotational springs,
centrifugal-tension law and moment-matched mass profiles.
It uses the minimum principle to cover arbitrary pointwise
blade deviations in the declared differential band. Exact
Ritz and residual inequalities enclose each entire rectangle
in common rigidity and squared speed. [Temple–Kato form bounds](https://arxiv.org/abs/math/0511408)

The results concern a linear, prestressed continuum model and
authored joint and rigidity ranges. Material-lot statistics,
attachment measurements, nonlinear response and qualification
remain open. [Frozen method](../../../../successors/blade-shared-rigidity-v1/README.md) ·
[Exact results](../../../../successors/blade-shared-rigidity-v1/results/study.json) ·
[Verification](blade-shared-rigidity-verification.json)
