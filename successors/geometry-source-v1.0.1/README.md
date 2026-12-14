# Corrected APC separator view

The [original protocol](../geometry-source-v1/protocol.json) and all six raw
files stay unchanged. Original first outputs retain three APC grammar refusals
and three unavailable pairs. The [deviation](protocol.json) admits zero or one
empty line after the units header through separate ephemeral source views,
preserving original line IDs and every numerical field. Both exact integration
kernels remain frozen. No additional request or raw copy is made.

This correction is frozen before its first admitted comparison. It shares slot
construction/metadata while using separate parsers, source-line maps and
monomial versus Boole integration. All selected tables were already exposed;
no untouched holdout or independent measurement follows.

```sh
python3.11 -B run.py study capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION
python3.11 -B run.py audit capture --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B run.py study replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY
python3.11 -B run.py audit replay --freeze-sha256 FREEZE --acquisition-sha256 ACQUISITION --study-sha256 STUDY --audit-sha256 AUDIT
```

See the [findings](../../docs/results/2026/11-19/geometry-source-findings.md)
and [verification](../../docs/results/2026/11-19/geometry-source-verification.json).
