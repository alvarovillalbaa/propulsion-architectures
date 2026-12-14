# AE-03 finite whole-cycle error, version1.0.0

The [derivation](derivation.md) closes the missing finite-window boundary of
the [sine-onset study](../sine-onset-v1/README.md), using accepted modal norms
and a continuum spectral gap. It proves a squared-RMS O(1/N) enclosure for every
whole forcing-cycle window from onset. The [protocol](protocol.json) retains
all156queries across six authored windows and all parent unavailable labels.
Thresholds are sufficient mathematical certificates, not measured durations.

Use existing stdlib runtimes, from the owner, with bytecode writes disabled:

    python -B -m unittest discover -s successors/finite-cycle-v1/tests
    python -B successors/finite-cycle-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
    python -B successors/finite-cycle-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT

The [findings](../../docs/results/2026/11-21/finite-cycle-findings.md) link
exact outcomes,all tables and the external source/version pins. Capture creates
exclusive outputs; replay compares exact canonical bytes. No new beam solve,
calibrated material/forcing/clock data,physical validation or native admission.
Frozen scientific changes require a successor version; Storage Guard still
governs source export,fresh installation and large operations.
