# Rotating Rayleigh flap model v1

This successor tests the omitted sectional rotary inertia in the exposed
Euler-Bernoulli crossing/forced-response studies. Read the
[derivation](reference.md) and [frozen protocol](protocol.json).

The full model adds both rotary mass and the associated negative spin-stiffness
term. An intentionally incomplete mass-only ablation tests their distinction.
Eighteen FE crossing cases and18 independent spectra cover1P/2P/3P through3000RPM.
The72 matched unit-force conditions give216 FE and216 independent polynomial
forced solves. The full model repeats all60 exposed parent conditions; the
mass-only ablation repeats the12 center conditions.1N/50N alternatives are
linear scalings, not independent physical observations. Forces and damping
remain hypothetical, and formal out-of-regime solutions must be retained.

Using an existing compatible Python runtime, without installation:

```sh
python -B -m unittest discover -s successors/blade-rayleigh-v1/tests/unit
python -B successors/blade-rayleigh-v1/study.py seal
python -B successors/blade-rayleigh-v1/study.py capture --freeze-sha256 FREEZE
python -B successors/blade-rayleigh-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-rayleigh-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python -B successors/blade-rayleigh-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Seal/capture/audit are exclusive first attempts. Replays read existing bytes.
Scientific corrections after sealing require a successor and deviation; source
and first outcomes stay frozen. Prior analytic count claims do not transfer
to this operator. No shear,rotor coupling,aeroelasticity,physical damping/load
identification,qualified strength,fatigue or operation is established.
