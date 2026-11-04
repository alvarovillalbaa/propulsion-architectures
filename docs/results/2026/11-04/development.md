# Development evidence and limits

AE-03 alone was selected because AE-01 is delivered and the supplied execution
plan places AE-03 beside it; FND-01 is the only required exchange prerequisite.
No existing project source or dirty worktree was changed. The only new owner
repository is `propulsion-architectures`.

The initial prefreeze checks found a buffer-deficit assertion that confused a
power-limited buffer with an energy-limited one, and an absolute-roundoff assertion
on a large energy sum. Explicit peak-power shortfall output and normalized
conservation assertions corrected those checks before freezing. A lossless-chain
case exposed zero cooling conductance; the model now handles it before any frozen
pilot outcome. The original exploratory baseline remains preserved.

After v1 numerical/source-export checks, a final audit found instantaneous
buffer power was under-sized using interval averages. `buffer-peak-regression.json`
proves the old-source failure and corrected-source pass. V1 source, original
freezes and all outcomes are preserved. V2 uses new disjoint pilot/main worlds
and independently committed freezes. No v1 result was silently corrected.

The original supplied spec uses Markdown hard breaks. Its source bytes are
preserved; `.gitattributes` marks that source snapshot's whitespace intentionally.
All authored changes pass `git diff --check`. A source register records that
NASA's full hydrogen-electric PDF timed out: only its retrieved abstract/metadata
was used. No unread paper results are claimed.

Storage Guard reported 16.4 GiB free versus 34 GiB required. No environment,
dependency install, build, database or large checkout was created. FND-01's
existing matching validation packages were reused read-only, with bytecode writes
disabled. No earlier task's storage exception was reused. Temporary gitless
exports are task-owned, bounded and removed by their context manager.

The user authorized branches, commits and PRs and explicitly waived review.
Numerical/software verification remains required and performed; scientific
human review remains deferred. Source export is a second installed-interpreter
check, not fresh-install, empirical, production or certification proof.
