# Continuous ramp energy and buffer sizing bounds

Version 1.0.1 corrects the comparison adapter's mapping from native
`carrier_input_J` to this study's `converter_input_J`. The
[frozen v1](../continuous-buffer-energy-v1/README.md) retains all 18 first
adapter errors. Inputs, numerical kernels, meshes and thresholds are unchanged;
the repeated calculations are not new independent evidence.

This additive AE-03 study encloses fuel-cell input, stored buffer withdrawal,
source losses and waste heat under the native continuous shaft ramps and
piecewise-linear component maps. It extends the earlier power-only screen;
native midpoint energy/thermal histories remain unchanged.

Read [reference.md](reference.md), [protocol.json](protocol.json) and the frozen
input/source bindings. Six synthetic profiles and three FC fractions produce
18 cases, each evaluated on four nested partitions. No source card is calibrated
from the NASA voltage proxies and no measured aircraft or independent physical
validation is introduced. The native light reference is retained alongside
authored ramp/reversal/discontinuity controls.

Directed Decimal60 elementary operations enclose the maximal FC output under
the declared upward-rate limit and instantaneous downward curtailment. Exact
interval-rate bounds integrate continuously between partition nodes. A separate
route uses exact Fraction local equations and Decimal80 directed accumulation;
it imports no primary numerical kernel. The written derivation and arithmetic
libraries remain trusted, not formally verified.

The result includes a conditional interval for required buffer mass under the
card's usable energy and power densities. A buffer-resource comparison is not
a full installation decision. Coolant temperature, thermal sizing, aircraft
mass feedback, physical FC dynamics, energy superiority and optimal dispatch
remain unqualified. No point trajectory is invented from unrelated bound extrema.

```sh
# Existing Python 3.11+; from this directory:
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 SHA
python3 -B study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

First claims and results are exclusive. Source/protocol changes after sealing
require a successor and preservation of first outcomes. Use standard library
and existing runtimes only. No dependency installation, copied export, fresh
installation, publication or physical operation is implied.
