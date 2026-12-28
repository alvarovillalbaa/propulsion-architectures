# Displaced-radius centrifugal feedback

Version: `ae03/centrifugal-feedback/1.0.1`.

The [original v1](../centrifugal-feedback-v1/README.md) failed ten independent
matrix-agreement gates. This successor changes only primary Simpson resolution
from512 to2048 cells. Physical inputs,static profiles,reference Gauss resolution,
all tolerances and proof formulas are unchanged. Earlier first bytes remain
immutable; reused cases supply no new independent confirmation.

One question: how does retaining radial extension in the centrifugal load
change the inherited static states and their two-field tangent problem?
This successor derives its static and dynamic terms from one potential.
It preserves the [parent axial-inertia study](../axial-torsion-v1/README.md)
and all earlier first results, including failed replays and static screens.
The [reference](reference.md) states the equations and proof boundaries.

The [protocol](protocol.json) registers the same exposed36 conditions;
these are matched model comparisons, not new observations or a holdout.
The [development record](development.json) covers distinct rod fixtures,
exact energy/unit/index identities and preseal errors. The
[source contract](source-contract.json) binds reused bytes; the
[deviation record](deviation.json) explains what changes scientifically.

Run using existing Python3.11 or3.12, no installation:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 EXTERNAL_FREEZE
python3 -B study.py audit --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY
python3 -B study.py replay --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY
python3 -B study.py audit-replay --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY --audit-sha256 EXTERNAL_AUDIT
```

`seal`, `capture` and `audit` create exclusive first claims/results. They do
not overwrite prior attempts. Replays read the original bytes and require
exact equality. Scientific changes after sealing need a successor version.

The continuous proof encloses coupled equilibria and supplies positivity
plus broad first-frequency bounds. Exact finite spectral indices certify
serialized pencils only. Numerical matrix contrasts exclude continuum
quadrature/background/spatial errors and do not establish physical effects.
Material, full rotor, dynamic stress/fatigue and operating qualification
remain absent. Failed Storage Guard permits bounded stdlib work and existing
read-only runtimes only; no export/fresh installation or publication follows.

