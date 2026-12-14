# AE03 coefficient-curve compatibility v1

Last updated: 2026-11-19

This successor reuses six exposed UIUC advancing sweeps in place. It constructs
complete sharp allowance-versus-slope tradeoffs for CT and CP in individual
and pooled nominal low/high-RPM runs, with optional nonincreasing shape.
Read the [protocol](protocol.json), [cards](inputs.json) and [derivation](reference.md).
The 36 families retain all signed source rows and every incompatibility.

The root execution helper freezes source bindings, theory, code and T2 controls
before the full matrix. Study and separate parser/certificate auditor write
first outcomes exclusively; exact replay requires external pins:

```sh
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

See [findings](../../docs/results/2026/11-19/curve-compatibility-findings.md)
and [verification](../../docs/results/2026/11-19/curve-compatibility-verification.json).
Printed J centers are fixed mathematical coordinates; printing boxes are not
physical uncertainty. Caps/budgets are authored, specimens are not authenticated
and no RPM/Reynolds/material effect or native map validity is established.
Earlier source bodies, models and first outcomes stay unchanged. No networking,
installation, hardware, publication or operating authority is introduced.
