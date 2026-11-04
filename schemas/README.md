# Exchange versions

Last updated: 2026-11-04

`component-card.schema.json` defines `urn:ae03:component-card:v1`.
`validate_card` adds the full numerical/chain boundary checks, including rejection
of `tests/fixtures/invalid-card.json`. The invalid fixture has valid generic
JSON structure and deliberately lacks a required electrical subsystem.
`component_cards/battery.json` is a valid fixture. Structural validation alone
cannot prove component completeness or physical behavior.

Other domain identifiers in FND-01 envelopes describe these version-1 formats:

| Identifier | Payload shape | Semantic verifier |
|---|---|---|
| `urn:ae03:mission-set:v1` | Array of grouped scenario objects with `mission`, world, family and paired factors | `validate_mission` for each mission; `scripts/verify.py` for split/grid completeness |
| `urn:ae03:study:v1` | Protocol ID/digest, counts, scheduled/attempted, complete evaluation rows | `scripts/verify.py`; immutable replay via `study.py` |
| `urn:ae03:analysis:v1` | Denominators, H1/H2/H3 outcomes, frontiers, thresholds, paired effects | `analyze.py --check` recomputes from full ledger |
| `urn:ae03:system-cards:v1` | Version, project, mission, five system results, input/component hashes, limits | `export.py --check` binds to frozen producer rows; consumer must revalidate applicability |

These are semantic format identifiers, not remotely resolved schema URLs.
FND-01 schemas are vendored unchanged under `fnd01/`, version 0.1.0. The released
validator checks raw payload hashes, paths, budgets, denominators, bindings and
cross-record identity. It is an optional read-only verification dependency,
never a dependency of runtime mission calculations. No new dependency was
installed. A passing envelope cannot upgrade synthetic evidence to measured.
