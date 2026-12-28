# First-flap order changes in the rotating beam

Each of the three rotating reversal cases has **one crossing per
adjacent profile comparison** across 0–3,000 rpm. Both comparisons
retain the stationary order up to their respective crossings and
retain the reversed order above them. The uniform–complementary
comparison crosses first in all three cases, 44.8 to 121.6 rpm before
the outboard–uniform comparison. Each comparison uses its own pair
of adverse material and joint settings from the earlier model.
[Joint-scatter study](blade-joint-scatter-findings.md)

| Nominal root stiffness (N·m/rad) | Independent rigidity variation | Joint stiffness variation | Common rigidity factor | Uniform–complementary crossing (rpm) | Outboard–uniform crossing (rpm) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,792 | 0% | ±0.7351% | 1.10 | 2,688.846588–2,688.855172 | 2,810.387134–2,810.400010 |
| 7,168 | 0% | ±3.1481% | 1.05 | 1,913.380622–1,913.389206 | 1,958.227157–1,958.232880 |
| 7,168 | ±0.1% | ±2.1187% | 1.10 | 2,334.754943–2,334.760666 | 2,430.707931–2,430.716515 |

Table endpoints are rounded outward. The exact intervals are narrower
than 0.013 rpm. Five reach the registered 0.01 rpm target. The remaining
1,792 N·m/rad outboard–uniform interval is 0.012875 rpm wide to six
decimal places. At that interval's last three probes the individual
spectral bounds still overlap, leaving the signs inconclusive.
[Exact refinement result](../../../../successors/blade-order-crossings-v1.1/results/study.json)

The original capture certifies the sign of the gap over 201 closed
speed cells and localizes every possible zero to six cells of width
0.732422 rpm each, rounded to six decimals. It proves uniqueness in
two cells. The follow-up shortened the outer secant offsets to 1 rpm
after inspecting the first slope bounds. Concavity of the individual
first eigenvalues then certifies a decreasing gap throughout the four
remaining cells. The follow-up audit independently checks 16 secant
spectral points and 51 refinement probe signs. Both studies reproduce
byte for byte in a temporary Gitless export.
[First protocol](../../../../successors/blade-order-crossings-v1/README.md) ·
[Refinement protocol](../../../../successors/blade-order-crossings-v1.1/README.md) ·
[Verification](blade-order-crossings-verification.json)

The intervals apply to fixed parameter paths of the continuous
prestressed beam with three mass profiles and an elastic root. The
pair-specific adverse corners do not describe a simultaneous
three-profile ordering. Measured stiffness versus load, measured
modal crossings and forced response remain open.
[Available measurement sources](blade-joint-measurement-sources.md)

## Reproduce from the owner repository

```sh
python3.12 -B tools/verify_blade_crossing_export.py \
  --replay-python "$(command -v python3.11)"
```

The first capture requires an existing `results/` directory. Its
initial command lacked that directory and exited before creating the
exclusive marker or evaluating any case. The same frozen command ran
after the directory was created. The first isolated export omitted the
parent attempt marker and stopped during loading. The reproduced export
includes the marker and verifies its digest.
