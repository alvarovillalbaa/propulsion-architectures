# Certified numerical rotating load extrema

Version `ae03/rotating-extrema/1.0.0`, 2026-11-20.

This successor evaluates the rotating endpoint values left pending by the
[load-order theorem](../spin-load-order-v1/README.md). It retains all eight
authored cases, all 40 fixed-force/moment load classes and their original domain
labels. The body load remains fixed. No physical load or material is identified.

The [derivation](derivation.md) uses lower/upper step-tension operators and
certified positive-series Dirichlet-to-Neumann layers. It computes continuous
load integrals, with no sampled-quadrature or mesh-difference error claim.
The [protocol](protocol.json) retains 280 score rows across zero speed and
16/32/64 refinements at1500/3000RPM; all 120 final views and unresolved numerical
widths remain. Finite-cap extrema are attained; uncapped atoms remain relaxed
limits of ordinary densities.

The separate audit reconstructs source mass/tension and cap load intervals,
eliminates in the opposite direction and checks every score. Directed interval
arithmetic and analytic primitives are explicitly shared. Existing continuum
references are reused for fourteen cross-checks, without a new observation,
independent arithmetic library or formal proof checker.

See [study](results/study.json), [audit](results/audit.json),
[operator tape](results/operators.json.gz),
[findings](../../docs/results/2026/11-20/rotating-extrema-findings.md) and
[verification](../../docs/results/2026/11-20/rotating-extrema-verification.json).

```sh
python3 -B -m unittest discover -s successors/rotating-extrema-v1/tests/unit
python3 -B successors/rotating-extrema-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/rotating-extrema-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use the exact pins in the owner verification. No install or network request is
needed. No old protocol, first outcome or failure is overwritten. These are
numerical enclosures of the written static operator, with actual rotating-blade,
material, aerodynamic, fatigue and aircraft qualification open. No native or
consumer admission, hardware, publication, operating authority or recovered-laptop
merge. Source export/fresh installation remain storage-gated.
