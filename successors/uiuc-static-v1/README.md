# Published static propeller coefficients: a fixed local prediction comparison

This successor acquires three small UIUC static sweeps and compares constant
and RPM-linear coefficients, each calibrated on the same two lowest RPM groups.
All remaining RPM groups are evaluation. It also reconstructs a numerical
static figure of merit relative to an ideal disk. There is no change to the
original powertrain, mechanics, material or fatigue studies.

Read [requests](requests.json), [protocol](protocol.json),
[theory](reference.md), [source review](source-review.json),
[source bindings](source-binding.json),
[findings](../../docs/results/2026/11-19/static-propeller-findings.md) and
[verification](../../docs/results/2026/11-19/static-propeller-verification.json).

The local freeze precedes selected data GETs. Source-index metadata and broad
published trends were already exposed. Published repeated sweep rows are not
new independent specimens, globally untouched data or uncertainty calibration.
Redistribution rights remain unresolved; local source analysis does not infer
publication permission. There is no hardware or operating authority.

Use the external hashes in the verification receipt, with existing runtimes:

```sh
python3.11 -B transfer.py prepare --freeze-sha256 FREEZE
# Execute each printed direct curl command once and record its terminal code.
python3.11 -B transfer.py record --freeze-sha256 FREEZE --id CURVE --returncode CODE
python3.11 -B transfer.py finish --freeze-sha256 FREEZE
python3.11 -B study.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION
python3.11 -B audit.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

First source/results are exclusive; no retry, row exclusion, replacement curve,
postcapture threshold change or model selection is allowed. Failures remain.
The small standard-library operation stays within 8 MiB new evidence, while
Storage Guard continues to gate installations, exports and the large EN05
registered capture. No environment, database or source-tree copy is created.
