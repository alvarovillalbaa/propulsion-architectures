# First-flap reversal across 0–3,000 rpm

The smallest modeled variation in root stiffness that permits a
full first-flap reversal is enclosed in three intervals over
**0–3,000 rpm** and common bending scales **0.9–1.1**. The lower
endpoint of each interval rules out reversal everywhere in the
domain. The upper endpoint has a simultaneous witness at
3,000 rpm and common scale 1.10 in every case.
[Method](../../../../successors/blade-domain-reversal-v1/README.md)

| Nominal root stiffness (N·m/rad) | Independent bending allowance (± ppm) | Reversal excluded through (± ppm) | Simultaneous reversal attainable at (± ppm) | Bracket width (ppm) | Cover rectangles |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,792 | 0 | 14,257 | 14,367 | 110 | 60 |
| 7,168 | 0 | 50,090 | 50,169 | 79 | 42 |
| 7,168 | 1,000 | 44,627 | 44,719 | 92 | 50 |

The spring allowance is a symmetric relative half-width around
the nominal rotational stiffness. The witnesses reverse the order
of the outboard-force, uniform and complementary profiles using
one admissible stiffness choice for each blade. All six endpoint
claims cover the same continuous beam model. The bracket widths
meet the registered 128 ppm target.
[Exact certificates](../../../../successors/blade-domain-reversal-v1/results/study.json)

For the 7,168 N·m/rad case with uniform bending, the earlier
point witness used common scale 1.05 and 51,840 ppm. The new
point at scale 1.10 reduces the witnessed upper allowance by
**1,671 ppm**. At the same nominal spring, admitting ±0.1%
independent bending variation reduces the full-domain threshold
by at least **5,371 ppm**. The comparison follows from the
non-overlapping enclosures.
[Previous point comparison](blade-three-way-order-findings.md)

The independent audit verifies the 152 rectangles in the final
covers and all nine strict eigenvalue inequalities at the upper
points. The capture reproduces byte for byte in a read-only
Gitless export. The point
witnesses establish attainability inside the domain. The exact
minimum and its common speed and rigidity remain unresolved
inside the brackets. The mass profiles and root-spring law
are modeled. Independent material and rotating attachment
measurements remain necessary for physical transfer.
[Physical source intake](../11-28/blade-joint-measurement-sources.md) ·
[Verification](blade-domain-reversal-verification.json)

## Replay from the owner repository

```sh
study=successors/blade-domain-reversal-v1
freeze=b6255b3c400221e4fe600b83d59d6e5515d0cd3bb8ef750f7bb44d2eda264d06
capture=e600d159e9ef300cdef4fea31723b380c3a810f81cf33b95a67f2709b2daece9
python3.11 -B "$study/run_domain.py" replay --freeze-sha256 "$freeze" --study-sha256 "$capture"
python3.12 -B "$study/run_domain.py" audit --freeze-sha256 "$freeze" --study-sha256 "$capture"
python3.12 -B tools/verify_blade_domain_export.py --freeze-sha256 "$freeze" --study-sha256 "$capture" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
