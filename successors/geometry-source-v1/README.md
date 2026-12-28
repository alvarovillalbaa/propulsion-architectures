# AE03 published geometry source comparison

The [protocol](protocol.json),[source review](source-review.json),
[exact requests](requests.json) and [derivation](reference.md) define a
source-exposed descriptive comparison of three nominally matching UIUC/APC
chord profiles. The original static and structural models remain unchanged.
No specimen correspondence, physical uncertainty or aerodynamic load is inferred.

After local freezing and six terminally recorded direct source requests:

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION
python3.11 -B audit.py capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

First outputs refuse overwriting. [Findings](../../docs/results/2026/11-19/geometry-source-findings.md)
and the [verification receipt](../../docs/results/2026/11-19/geometry-source-verification.json)
record all source slots, exact moments and continuous discrepancy requirements.
Raw source rights remain unresolved for redistribution; local retention is not
publication authorization or physical qualification.
