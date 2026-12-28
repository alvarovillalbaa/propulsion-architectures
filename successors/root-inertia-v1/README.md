# Stationary root inertia and readout ambiguity

Read [inputs](inputs.json), [protocol](protocol.json), [derivation](reference.md)
and [findings](../../docs/results/2026/11-19/root-inertia-findings.md).
The study extends the massless spring/rod with one concentrated root inertia.
It does not replace the earlier observable,energy chain or spinning models.

After the local freeze,from this directory:

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

Use actual SHA256pins in the [verification receipt](../../docs/results/2026/11-19/root-inertia-verification.json).
All new inertia/support values and readouts are authored mathematical cases.
No physical identification,rotor stability or operating authority is established.
