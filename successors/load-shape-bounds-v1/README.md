# Load-shape bounds at fixed force and root moment

Version `ae03/load-shape-bounds/1.0.0`, 2026-11-20.

This successor bounds tip displacement over **every** nonnegative integrable
load with prescribed force and root moment, with or without an authored
load-density cap. It retains all eight cases of the
[spanwise parent](../spanwise-blade-v1/README.md), including its three
outside-domain cases. The parent's fixed body load remains fixed.

The [derivation](derivation.md) proves a complete capped feasibility criterion
and attained extremizers: a central loaded band minimizes displacement; outer
loaded bands maximize it. Uncapped sharp limits require atomic relaxed loads
and are approached by ordinary densities; they are not called attained
distributed-load witnesses. For a prismatic beam with midspan load centroid,
the uncapped upper/lower displacement ratio is exactly 8/5.

The [protocol](protocol.json) registers 40 case/cap slots and 21 finite-density
limit approaches. Exact cubic influence integration is checked separately by
backward force/moment equilibrium and forward curvature integration, with an
independent decimal-token parser. Both share the written theorem and parent
source, without an independent measurement or formal proof checker.

See the [study](results/study.json), [audit](results/audit.json),
[findings](../../docs/results/2026/11-20/load-shape-findings.md) and
[verification](../../docs/results/2026/11-20/load-shape-verification.json).

```sh
python3 -B -m unittest discover -s successors/load-shape-bounds-v1/tests/unit
python3 -B successors/load-shape-bounds-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/load-shape-bounds-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use the exact pins in the owner verification. No installation, source download
or external service is required. The native API, all old freezes/first outcomes
and failures remain unchanged. These are bounds of the stated unprestressed
operator. Actual spinning-blade response, measured aerodynamic cap/material
properties, strength, fatigue and rotor qualification remain open. No native or
consumer artifact is admitted as physical equipment; no hardware, publication
or recovered-laptop merge occurs. Source export/fresh installation remain
storage-gated.
