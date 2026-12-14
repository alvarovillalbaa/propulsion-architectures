# Continuous coolant-temperature envelopes

This additive AE-03 study propagates coolant temperature and signed rejected
heat under the inherited continuous shaft/FC dispatch. It compares original
ambient histories with an authored 320 K stress, without resetting thermal
state at segment boundaries. All 18 dispatch cases are reused for 36 conditions.
Their resource failures and unresolved energy-width diagnostic remain separate.

Read [reference.md](reference.md), [protocol.json](protocol.json) and the frozen
input/source contracts. The cooling design uses the native executed capacity
and conductance, with unchanged hypothetical component maps. No new equipment
parameter or empirical temperature observation is introduced. The trajectories
assume delivery of required shaft demand using the required buffer; they do not
predict actual delivered temperature when the legacy buffer is insufficient.

Constant-forcing comparison solutions enclose the variable heat-driven ODE.
They bound temperature throughout each cell, not only actual sampled endpoints.
The primary uses directed Decimal60 Taylor/scaling exponential bounds. A separate
Fraction/Decimal80 route uses library-exponential bracketing and its own thermal
recurrence. The derivation/arithmetic libraries remain trusted, not formally
verified or physically calibrated.

```sh
# From this directory, existing Python 3.11+ only:
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 SHA
python3 -B study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

First claims/results are exclusive. Freeze source/protocol before new thermal
outcomes; preserve all earlier failures and first bytes. Passing a temperature
screen clears neither buffer-resource uncertainty nor complete installation,
aircraft, material, hydrogen-feed or physical operating validity. No new
installation, source export, physical operation or publication is authorized.
