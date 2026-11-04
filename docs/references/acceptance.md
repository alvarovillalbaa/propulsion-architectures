# AE-03 acceptance map

Last updated: 2026-11-04

This is computational development delivery against the supplied spec, with
real-equipment evidence limitations preserved. Numerical verification does not
complete empirical validation or aircraft/fuel qualification.

| Requirement | Implemented artifact and inspected evidence | Boundary |
|---|---|---|
| R1 complete boundary and separate efficiencies | `component_cards/`, `model.py`, full mass/volume/energy ledgers; Decimal verification of every stored ledger | Shaft-driven only; propulsive efficiency is separate |
| R2 constant and transient verification | 28 unit tests, `validation/diagnostics-v2.json`: five analytic cases, 30,400 Decimal intervals, 160 step-refinement cases | 0.1% analytic/1% transient gates pass; no physical accuracy claim |
| R3 five branches | Five cards and five-way baseline/ablation/speculative matrix, all 3264 attempts retained | Every branch is data-limited for actual equipment; maps are synthetic |
| R4 same missions, uncertainty, ablations, unmet demand | 96 matched profiles, 16 groups, 34 arms; four isolated omissions; explicit buffer shortfall and unknown shaft delivery in deficient inputs | Required sizing does not create a free energy source; global aircraft feasibility unknown |
| R5 provenance/domains/holdouts/break-even limits | Source register, cards, split/freeze hashes, held-out shape/worlds and interpolation fixtures; analysis brackets and technology thresholds | No trained surrogate or independent empirical holdout; no feasible crossing demonstrated |
| R6 H1–H3 and reusable artifacts | `reports/thesis.md`, JSON/CSV analysis, `examples/system-cards-v2.json`, FND-01 envelopes | H1 conditional accounting result; H2 not supported; H3 empirically inconclusive |
| T1 taxonomy/cases/boundary/maturity | `docs/models/decisions/scope.md`, reference missions and frozen protocol | Public-reference scales; chosen synthetic profile/limits, not actual flight histories |
| T2 evidence cards and analytic fixtures | Card schema, valid/invalid fixtures, unit tests and diagnostics | T2 fixtures; no commercial curve claims |
| T3 mission adapters and unsupported states | Public Python API and CLI; finite-grid fuel-cell rating choice | No jet/thrust, geometry, mass feedback or hardware |
| T4 matched comparisons and analysis | Pilot/main ledgers, 4 ablations, correlated draws, speculative scenario, frontiers, threshold and bracket analysis | Complete failure denominators; conditional confidence limits |
| T5 models/thesis/evidence plan | README, model reference, thesis, portable system cards and source-export check | Fresh install, empirical data and human scientific review remain unproven/deferred |

The common method's scope/source/rights gates are recorded in the decision and
source register. Pilot and main protocols were committed before their outcomes.
V1 is superseded for interval-average buffer-power sizing; complete original
source, freezes and outcomes are preserved. V2 corrects it, freezes new protocols
and uses disjoint worlds. No v2 code or outcome changed after freezing. Scientific
human review is explicitly deferred by the user, not reported as performed.
G6 physical/product extension is outside this development release.

The initial exploratory `validation/baseline.json` belongs to root revision
`1d9bd88` and predates an added unmet-buffer output diagnostic. Pilot/main use
the subsequent frozen code bindings. Its original result is preserved.
