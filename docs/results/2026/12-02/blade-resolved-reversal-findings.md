# First-flap reversal with ±0.01 Hz reading error

Requiring the reversed order to remain identifiable under ±0.01 Hz
error per reading raises the required root stiffness scatter in all
three modeled cases. For the 1,792 N·m/rad root, the new interval is
**25,805–26,001 ppm**, compared with 14,257–14,367 ppm for strict
reversal. The calculation retains the continuous 0–3,000 rpm and
0.9–1.1 common bending scale domain.
[Method](../../../../successors/blade-resolved-reversal-v1/README.md) ·
[Strict reversal](blade-domain-reversal-findings.md)

| Nominal root stiffness (N·m/rad) | Independent bending allowance (± ppm) | Strict reversal bracket (± ppm) | Resolvable reversal bracket (± ppm) | Minimum upward shift (ppm) |
|---:|---:|---:|---:|---:|
| 1,792 | 0 | 14,257–14,367 | 25,805–26,001 | 11,438 |
| 7,168 | 0 | 50,090–50,169 | 76,498–76,694 | 26,329 |
| 7,168 | 1,000 | 44,627–44,719 | 71,042–71,238 | 26,323 |

The allowance is the symmetric relative half-width of root spring
variation about the nominal stiffness. Each lower endpoint excludes
the resolved order over the whole modeled domain. Each upper
endpoint has a simultaneous witness at 3,000 rpm and common bending
scale 1.10. The three widths are 196 ppm, within the registered
256 ppm target. At 7,168 N·m/rad, admitting ±0.1% independent rigidity
variation lowers the resolved threshold by at least 5,260 ppm.
[Exact certificates and search trace](../../../../successors/blade-resolved-reversal-v1/results/study.json)

Each adjacent reversed gap must exceed 0.02 Hz. The two gaps
together require an outer gap above 0.04 Hz. At the archived strict
reversal points, the largest possible outer gap is at most 0.112 mHz
across the three cases. With more joint scatter, the new witnesses
certify outer gaps above 0.04005 Hz and both adjacent corner gaps
above 0.0650 Hz. One uniform-profile setting can satisfy both
adjacent conditions because its first frequency varies continuously
between the two corners.

The independent audit verified all 187 cover rectangles, three
archived point exclusions and nine attaining gap inequalities.
The capture replayed byte for byte in a read-only Gitless export.
The native unit, pilot/main, diagnostics and contract checks passed.
[Verification](blade-resolved-reversal-verification.json)

The ±0.01 Hz error is an assumed measurement bound. The threshold
applies to the modeled profiles, prestress and linear root springs.
Frequency measurement error, rotating attachment stiffness and
specimen-to-specimen variation still need physical evidence.

## Reproduce the verification

```sh
python3.12 -B tools/verify_blade_resolved_export.py \
  --freeze-sha256 765696c9a577f064e108e47f98e66f0ff4e3ade414228efb6f4e01a2b5e3ac34 \
  --study-sha256 ed8cde312cf193790cad99870e2fd8687dbc82ac417bc65901a543d0516cc1fb \
  --replay-python python3.11 --audit-python python3.12
```
