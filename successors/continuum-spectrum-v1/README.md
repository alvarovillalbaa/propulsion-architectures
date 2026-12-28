# Continuous first spectra for the two source operators

Version: `ae03/continuum-spectrum/1.0.0`.

One question: which displaced-radius/reference-load first-frequency changes
can be resolved for the continuous two-field models? The
[parent feedback study](../centrifugal-feedback-v1.0.2/README.md) certified finite
matrices and broad continuous positivity. This successor uses its admitted
static states and the [reference-load states](../axial-torsion-v1/README.md)
without changing either physical model or solving another equilibrium.

The [derivation](reference.md) gives the operator domain,second-eigenvalue gap,
continuous energy quadrature and vector residual bounds. Saved finite vectors
are parsed as exact rational sine-trial coefficients;they are not assigned
exact continuum eigenvector status. Two proof resolutions are intersected.
Separate flux shooting supplies a numerical control only.

The [protocol](protocol.json),[source contract](source-contract.json),
[development](development.json) and [deviation](deviation.json) expose source
reuse,distinct analytical/manufactured fixtures and the trusted boundary.
All36 cases and earlier finite increases were visible before this study;
there is no new observation,fit,holdout or independent confirmation.

Run with existing Python3.11/3.12 and no installation:

```
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 EXTERNAL_FREEZE
python3 -B study.py audit --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY
python3 -B study.py replay --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY
python3 -B study.py audit-replay --freeze-sha256 EXTERNAL_FREEZE --study-sha256 EXTERNAL_STUDY --audit-sha256 EXTERNAL_AUDIT
```

First claims and results are exclusive;replay never overwrites them. Any
scientific correction after sealing requires a successor. Failed/unresolved
outcomes and every earlier source version remain preserved.

The proof concerns first frequencies of these restricted continuum operators.
Shared scalar arithmetic,section,static enclosures and derivation remain trusted;
there is no independent formal checker. Higher modes,physical accuracy,full
rotor coupling,material identification,forcing,damping and strength/fatigue
qualification remain open. The27 static passes and9 failures keep their
authored approximation meaning,without physical operating or control authority.
Failed Storage Guard permits bounded stdlib work and existing read-only runtimes;
there is no installation,source export,fresh-install proof or publication.

