# Same-temperature pressure conditioning v1

This additive reference consumer asks whether a pressure-induced increase in
gross reversible gas-reaction work remains after complete feed and product
conditioning between identical endpoints. It independently checks immutable
EN-02 H2/O2/H2O(g) Shomate data, then reports signed work, heat, losses and
entropy generation for pure separated ideal streams. The
[canonical derivation](../../docs/research/2026/2026-11-17/pressure-conditioning-boundary-v1.md)
defines the accounting boundary and equations.

The registered matrix is exactly 3 temperatures (500, 700, 1000 K), 6 pressure
profiles, and 2 authored isothermal work-efficiency profiles (1/1 or .8/.8):
36 scheduled rows. Reversible pressure cancellation is a state-function identity.
Lossy conditioning reduces available work by `L` and generates entropy `L/T`.
Negative expansion work and signed heat remain visible. No feed-heating credit,
actual-air model, measured compressor/expander map, actual fuel-cell output,
device rating, installed mass, tank, environmental exergy or aircraft feasibility
is supplied. Separate temperatures have different thermal reference states.

## Public API

`pressure_conditioning.evaluate(raw_bytes, externally_trusted_raw_sha256,
work_profile)` accepts `reversible` or `lossy`. The SHA must come from a separately
reviewed producer handoff. Re-hashing arbitrary data does not authenticate its
source declarations. The fixed [input contract](input-contract.json) pins the
producer implementation, reference/card, schema, protocol and all 18 requests;
caller contracts cannot replace it. No producer package is imported. Every
species/property/activity, coefficient branch, reaction, electron and mass
ledger is independently recomputed before conditioning is calculated.

Returned decimal strings carry dimensioned `J/mol`, `J/(mol K)`, K and Pa values
per mole of H2O produced. `status=reference_balance_computed` supplies reference
accounting, with physical validation false and aircraft feasibility unknown.
Species `h(T)` uses the fixed 298.15 K datum plus sensible enthalpy; it is not
reset to formation enthalpy relative to elemental reservoirs already at T.
Water uses its Shomate fit's H coefficient, −241.8264 kJ/mol. O2 uses the upper
fit at 700 K; H2 retains its lower fit through 1000 K.

The fully specified private Decimal context has 70 digits. Per-field relative
arithmetic support is `1e-60*max(1,abs(expected))`; closure and paired work
residuals use absolute `1e-60` in their stated units. Tokens are finite decimal
strings of at most 128 characters and magnitude at most 1e30; a producer packet
is at most 256000 bytes. This is arithmetic support, with no physical uncertainty
model or empirical acceptance threshold. Coefficient-fit jumps are not phase
transitions or calibrated uncertainty. NIST compilation copyright is recognized;
only selected factual data and source citations are exchanged.

## Checks and capture

From the owner root, the tests use only two explicitly pinned local JSON unit
fixtures. These exposed pre-freeze software data came from
`storage-density/successors/gas-thermodynamics-v1/examples/`; they are neither
the first 18 producer outputs nor new measurements. Analytic checks cover all
six conditioning profiles at a separate T=600 K helper probe, derivatives,
source/ledger tampering, hostile Decimal contexts and failure retention.

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest discover -s successors/pressure-conditioning-v1 -p 'test_*.py'
PYTHONDONTWRITEBYTECODE=1 python3.11 -m unittest discover -s successors/pressure-conditioning-v1 -p 'test_*.py'
```

The following operations require coordinated review before the first capture.
`freeze` seals only the new stage and explicit immutable science dependencies,
excluding living top-level navigation. `register` additionally verifies the
externally reviewed complete EN-02 receipt, source freeze and payload sidecars.
It reads the bounded main payloads in the producer's owning directory; it does
not copy code or require imports. Main execution and replay require the externally
reviewed input-seal SHA, so a silently replaced local seal cannot establish trust.
The 18-slot manifest can retain typed upstream failures. A complete fit-boundary
diagnostic requires matching bytes and independently checked O2 knot values;
a typed failed diagnostic retains its cause and makes the overall CLI nonzero.

```sh
python3.12 -B successors/pressure-conditioning-v1/study.py freeze
python3.12 -B successors/pressure-conditioning-v1/study.py register --producer-receipt PRODUCER_RECEIPT --expected-producer-receipt-sha256 REVIEWED_RECEIPT_SHA
python3.12 -B successors/pressure-conditioning-v1/study.py record --expected-input-seal-sha256 REVIEWED_INPUT_SEAL_SHA
python3.12 -B successors/pressure-conditioning-v1/study.py check --expected-input-seal-sha256 REVIEWED_INPUT_SEAL_SHA
```

Each first result and sidecar uses exclusive creation. All 36 rows and 36 planned
comparisons remain, including errors and unavailable comparisons. Failed evidence
can replay exactly while the CLI still exits nonzero for an incomplete diagnostic.
A scientific correction after freeze requires a successor and preserved outcomes.
Original AE-03 source, studies and the older fixed-standard-state thermochemical
chain remain separate. This local seal is not external preregistration, independent
confirmation, a copied-source export or provenance authentication.
