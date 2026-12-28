# Continuous-speed flap crossings v1

Last updated: 2026-11-17

This AE-03 successor replaces RPM-sample sign changes with a full-range
critical-parameter count in each declared finite basis. It studies1P/2P/3P
over0..3000RPM, with16/32/64 Hermite elements and independent polynomial
orders12/18/24. Read the [derivation](reference.md), [protocol](protocol.json)
and [raw source contract](source-contract.json).

Every crossing counted at the cap retains an indexed bracket, normalized shape
and uniform/triangular load overlaps. Parent grid matches are descriptive;
no expected crossing count is prescribed. Complete finite-basis arithmetic
evidence is no continuum completeness, physical resonance or operating verdict.
Actual forcing/damping and response amplitudes remain absent.

Using an existing Python3.11+ runtime from this directory:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Inspect each raw digest before the next action. First claims and outcomes use
exclusive creation and survive interruption/failure; never remove a claim to
retry. Postfreeze scientific changes require a successor/deviation preserving
the original. No new environment, dependency, network runtime or source export
is required. FND checking, if separately executed, validates envelope/integrity
only. All old source, modal/static outcomes and scientific limits remain intact.
