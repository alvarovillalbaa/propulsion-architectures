# Independent rigidity variation narrows the first-mode ordering guarantee

The original first-flap order survives independent flexural
rigidity deviations of **±0.2805%** about the nominal value at
every shared speed from **0 to 3,000 rpm**. With **±0.2806%**,
the order reverses at zero rpm when the uniform profile takes
the upper rigidity and the complementary profile takes the
lower rigidity. The threshold is enclosed to one part per
million of nominal rigidity.
[Frozen result](../../../../successors/blade-rigidity-tolerance-v1/results/study.json) ·
[Original steady-spin comparison](blade-balanced-spin-findings.md)

| Rigidity deviation of each profile | Proof | Limiting profiles | Speed domain |
| ---: | --- | --- | --- |
| ±0.2805% | Strict original order throughout | Uniform and complement give the smallest certified lower margin | All 0–3,000 rpm |
| ±0.2806% | Strict reversal at permitted constant corners | Uniform frequency exceeds complement | 0 rpm |

The original ascending order is the outboard-force witness,
the uniform profile and the complement. The proof covers the
two adjacent comparisons in 26 closed bands. Four of those
bands come from one level of subdivision. The smallest bound
on the ordered squared-frequency gap exceeds **0.00035983 Hz²**,
on the uniform–complement band from 0 to 125 rpm. The reversal
witness exceeds **0.00058622 Hz²** in the opposite direction.
The 70 GPa authored material card would express the lower
deviation as ±196.35 MPa of Young's modulus at fixed geometry.

The bending form is monotone in local rigidity. The constant
opposite corners therefore cover every pointwise spanwise
rigidity field in the band, with the same line densities,
mass moments and centrifugal tension. The independent audit
reconstructs each trial by local integration. It checks the
scaled spectral denominators and the nonnegative second
derivative of every defect before applying the endpoint bound
on the whole band.
[Proof and reproduction](../../../../successors/blade-rigidity-tolerance-v1/README.md) ·
[Verification](blade-rigidity-tolerance-verification.json)

These bounds apply to the first undamped flap mode of the
authored continuous beam. The 70 GPa reference comes from the
fixture. Material-lot variation, simultaneous changes in geometry
and density, resonance excitation and fatigue remain open.
