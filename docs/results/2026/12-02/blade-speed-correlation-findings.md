# Speed matching preserves first-flap order across a wide speed band

The five inherited rotating triples tolerate **±1 mHz per reading**
with all realized shaft speeds between **2,900 and 3,000 rpm** and at
most **1 rpm** between any pair. The blades, material and root
parameters, and ±50 ppm gain assumptions stay fixed. Identical
speeds anywhere in the band allow more than **±9.55 mHz** of
additive error across the same triples.
[Prior independent-speed study](blade-reading-budget-findings.md) ·
[Coupled-speed method](../../../../successors/blade-speed-correlation-v1/README.md)

| Maximum pair separation (rpm) | Common signed reading halfwidth at 2,900–3,000 rpm (mHz) |
|---:|---:|
| 0 | 9.5512–9.6035 |
| 0.1 | 8.6795–8.7473 |
| 1 | 1.0364–1.0414 |
| 10 | Strict order fails at zero additive error for all five triples |

Brackets are rounded outward. The common budget is the smallest
of the five critical halfwidths. Strict order requires additive error
strictly below the critical value. At 1 rpm separation the limiting
case uses the 7,168 N·m/rad root, no bending scatter and independent
gain. The inherited rest case is separate. Across 0–100 rpm it still
admits a 1.9387–1.9808 mHz halfwidth with up to 10 rpm pair separation.

The initial 100 rpm, 1 rpm-separation result left the common threshold
between 0.9474 and 1.0414 mHz. The successor narrowed just the three
fixed-case intervals that straddled 1 mHz. It used closer external
secants with more subdivisions and kept the same speed constraints
and blade parameters. The other two cases already cleared 1 mHz
and retain their original bounds.
[First intervals](../../../../successors/blade-speed-correlation-v1/results/study.json) ·
[Refined intervals](../../../../successors/blade-speed-correlation-v1.1/results/study.json)

The first audit rebuilt 2,770 continuous-beam modal enclosures and
verified 1,047 speed cells across 72 probes. Fifty-two probes met the
registered 0.05 mHz interval width. The wider intervals remain in the
record. The refinement independently checked 293 modal enclosures and
77 cells. All three refined intervals met 0.005 mHz. Both studies
replayed byte for byte and rejected incorrect pins in Gitless source
stages. The underlying v1 and v2 native replay, diagnostics and
45-envelope FND-01 validation also passed.
[First verification](blade-speed-correlation-first-verification.json) ·
[Refinement verification](blade-speed-correlation-verification.json)

The result separates absolute speed drift from differences between the
three readings in the authored beam model. Real shaft-speed coherence,
loaded joints and instrument repeatability remain unmeasured.

## Reproduce the verification

```sh
python3.12 -B tools/verify_blade_correlation_export.py \
  --freeze-sha256 eecbb6a2d87590b1a999f62de9b9dec373e922720de913e7ad53a82744bca8f2 \
  --study-sha256 f984f85e5c5561e6822efac6528eb031fd1eee2936186f06f89dce4a9fdc3197 \
  --replay-python python3.11 --audit-python python3.12
python3.12 -B tools/verify_blade_correlation_refinement_export.py \
  --freeze-sha256 0e59bd16ec2a5971c19a0133e0423cd46261e252dd87751b708b1fddbf732233 \
  --study-sha256 d56588a79adb0d7cf7596a9267b22c4d87d06f14cd0c9f46099ff5416452025e \
  --replay-python python3.11 --audit-python python3.12
```
