# Native replay restoration

Recorded: 2026-11-18. Scope: AE-03 execution compatibility and evidence preservation.

Pilot/main replay and the full native verifier now pass on both existing Python
3.11 and 3.12 runtimes. The [baseline receipt](../../../../../docs/results/2026/11-18/native-replay-restoration-start.json)
first reproduced the previous state: helper check passed, while pilot replay,
main replay and the full verifier refused the additive source inventory.

`scripts/analyze_delivered_coolant.py` was a postcapture analysis utility, absent
from scientific freezes and source contracts. Its presence expanded the legacy
`scripts/*.py` inventory. It was moved to `tools/analyze_delivered_coolant.py`
at the same directory depth, preserving all 8,884 bytes, SHA-256
`ba5ed8c472ada762ac1b8583fd98c95da19d18a4515ee4935ada1c18b960cdfb`
and mtime. The [relocation receipt](native-replay-restoration-relocation.json)
records unchanged output paths and byte-identical check output. Both original
protocol inventories again contain exactly their original 23 source bindings.
No frozen source, input, protocol, inventory guard or time budget was changed.

The [3.11 receipt](native-replay-restoration-python311.json) and
[3.12 receipt](native-replay-restoration-python312.json) each record 28 unit tests,
272 pilot and 3,264 main scheduled evaluations, analysis/diagnostic/export checks,
the full verifier and both the relocated helper and root-compliance analysis.
The verifier accounts for all 3,536 sizing ledgers with disjoint pilot/main inputs.
The 3.12 FND check also passes 45 envelopes, 34 linked arm bundles, three tamper
rejections, five domain cards and the original schema pins.

Earlier command receipts retain their original path and refusals. The prior
root-compliance diagnosis's conservative no-relocation recommendation and its
saved `native_limit` flag remain historical evidence. This follow-up records the
new audit finding that the moved helper is outside immutable scientific source
sets; it does not rewrite that diagnosis. Whole-workspace manifests explicitly
map the one relocated payload rather than claiming that every old path remains.
Current helper commands are in the [tools guide](../../../../tools/README.md).

This restores execution, not empirical validation. Storage Guard reported
13.9 GiB free against 34.0 GiB required: current-source export and fresh
installation remain unexecuted. No new measurement, untouched holdout, physical
qualification, operating authority, publication or recovered-laptop merge follows.
The [verification receipt](native-replay-restoration-verification.json) records
the preservation and workspace checks.
