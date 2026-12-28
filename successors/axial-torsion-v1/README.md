# Finite axial inertia in the inherited torsion model

This successor restores the axial displacement's kinetic energy in the
[prestressed reference-dead-load model](../prestressed-torsion-v1.0.1/README.md).
It reuses the same 36 static states and strain screens, without solving new
equilibria or changing the prescribed load. The result has two dynamic fields,
axial displacement and torsion. Load feedback, bending/lag, warping inertia,
gyroscopic and aerodynamic effects remain absent; it is not a complete rotor.

The [derivation](reference.md) gives the mass-normalized Hessian and a continuum
bound for the first-frequency ratio to the parent. A separate numerical study
uses three nested sine spaces. Each coupled finite matrix is compared with its
own massless axial Schur pencil. The analytically eliminated scalar projection
is reported separately because finite axial truncation can change that comparison.

Exact integer inertia checks isolate four roots of each serialized finite
matrix and the first roots of both scalar/massless comparisons. They do not
certify continuum point frequencies. The continuum ratio theorem has its own
assumptions and source bounds. Numerically unresolved small shifts are retained.
All prior versions, failures and first outputs remain immutable.

The [protocol](protocol.json), [source contract](source-contract.json),
[deviation](deviation.json) and [distinct controls](development.json) are frozen
before fresh dynamic evaluation of registered cases. Capture/audit are exclusive.

```sh
python3 -B successors/axial-torsion-v1/study.py seal
python3 -B successors/axial-torsion-v1/study.py capture --freeze-sha256 SHA
python3 -B successors/axial-torsion-v1/study.py audit --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/axial-torsion-v1/study.py replay --freeze-sha256 SHA --study-sha256 SHA
python3 -B successors/axial-torsion-v1/study.py audit-replay --freeze-sha256 SHA --study-sha256 SHA --audit-sha256 SHA
```

All conditions are exposed inherited/authored inputs. No new measurement,
material identification, physical confidence interval, qualified operating
point or control authority follows. Under the failed Storage Guard, use only
bounded stdlib computation and existing read-only runtimes; no installation,
source export, fresh-install claim or publication is implied.
