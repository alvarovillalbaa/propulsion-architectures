# Transcription and source audit

Inspected 2026-11-16. Source: T. Muraki, F. M. Pattee and K. Masubuchi,
*Analysis of thermal stresses and metal movement during welding*, MIT Report
74-12 / NASA-CR-144074, 1974-06-30. The [NTRS metadata](https://ntrs.nasa.gov/citations/19760006409)
identifies document `19760006409` and states: “Work of the US Gov. Public Use
Permitted.” This records the notice for that report; it does not license any
unrelated database or imply NASA endorsement of this adapter.

The [downloaded PDF](https://ntrs.nasa.gov/api/citations/19760006409/downloads/19760006409.pdf)
was 1,834,490 bytes, SHA-256
`d2902fdc3da952453e0eeb2822095a2df3011578f8234f38f89784f87ec8e318`.
PDF page 19 was rendered locally and visually read. It is printed page 14,
Table 1. Only six property numbers and their two temperature coordinates were
transcribed into `parameters.json`. The task-owned temporary report and image
were removed after transcription; neither is a repository artifact.

| Original English quantity | At 0.0 °F | At 100.0 °F |
| --- | ---: | ---: |
| Density, lbm/in³ | 0.098 | 0.097 |
| Modulus, million psi | 10.18 | 9.94 |
| Reference yield, ksi | 40.50 | 39.80 |

The table title identifies alloy **6061**, temper **T6**. It does not identify
a property-table stock form, direction, lot or statistical allowable basis.
Section 3.2 describes a 0.25-inch-thick cylindrical-shell experiment; that context
is recorded separately and is not promoted into a property certification.
Section 2.5, printed page 12 / PDF page 17, explicitly describes reliance on
existing property data rather than new elevated-temperature property tests.

The density and modulus parentheses/units in the scanned table have inconsistent
SI labels or conversions. No parenthetical SI property value was used. The
adapter instead converts the visually confirmed English numbers using explicit
unit definitions. Printed Kelvin coordinates 255.4 and 310.9 are also rounded;
the adapter converts the original Fahrenheit coordinates directly. This choice
is an extraction policy, not a correction of the source report.

No fit residual, probability interval, measurement uncertainty or specimen
variability was established by this transcription. Interpolation and isotropic
consumer interpretation are new assumptions. Displayed reference yield is
excluded from the partial material card and can never complete its strength
assessment automatically.
