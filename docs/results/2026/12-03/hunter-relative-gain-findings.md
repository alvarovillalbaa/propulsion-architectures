# Relative scale required by Hunter's shared-pitch curves

The shared first-mode curves at 0°, 20° and 40° require the
multiplicative speed scale to exceed the frequency scale by at least
**about 2.807%** when individual speeds may vary by ±0.5 rpm. With
speeds fixed at their printed values, the minimum is **about 3.680%**.
Both results use the original ±0.005 Hz frequency allowance and
common additive corrections within ±100 rpm and ±15 Hz.
[Hunter, Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62) · [Earlier additive-offset study](hunter-common-zero-findings.md)

| Individual speed allowance | Enclosure of the minimum speed-to-frequency scale ratio | Optimal common speed correction | Optimal common frequency correction |
| --- | ---: | ---: | ---: |
| Printed speeds | 1.03679604–1.03679686 | +100 rpm | +12.652083 Hz |
| ±0.5 rpm | 1.02806938–1.02807019 | +100 rpm | +11.450317 Hz |

These are relative scales applied after the additive corrections.
At each speed correction, the 20° chord supplies a necessary lower
frequency correction. The angular lower bound grows with that
frequency correction and decreases along the chord boundary as the
common speed correction increases. This places the optimum at the
positive edge of the speed box in both comparisons. With half-rpm
allowances, the decisive 0° reading is at 3,583 rpm and the
40° extrapolation uses the 4,503 and 6,007 rpm readings. At printed
speeds, the decisive comparison is at the 40° reading of 2,530 rpm
against the 0° chord between 1,567 and 2,609 rpm.
[Method](../../../../successors/hunter-relative-gain-v1/README.md)

The corrected calculation reaches the symbolic 40° angular bound
with shared, concave curves through all 14 first-mode reading windows.
The numerical enclosures reflect the certified sine bounds. The
14 measured readings test the declared shape constraints. Actual
instrument scales and the physical cause of the discrepancy remain
unmeasured.

The first frozen calculation failed the independent angular check at
three fractional-speed knots. Its row labels supplied integer numerators
in place of fractional speeds. Version 1.0.1 uses the existing rational
squared-speed coefficients. Its independent audit checked 414 shape
inequalities and 60 derivative comparisons. The corrected result
replayed byte for byte in a read-only, network-denied Gitless export.
[First audit failure](hunter-relative-gain-v1-audit-failure.json) · [Corrected outcome](../../../../successors/hunter-relative-gain-v1.0.1/results/study.json) · [Verification](hunter-relative-gain-verification.json)
