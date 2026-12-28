# AE-03: delivered shaft power and coolant with finite resources

Date: 2026-11-18. Evidence: reused synthetic T2 fixtures, zero new measurements
or holdouts. This [frozen successor](../../../../successors/delivered-coolant-v1/README.md)
enforces the original installed usable carrier and buffer energies and buffer
power before calculating delivered shaft power and coolant temperature.
The previous [required-demand thermal findings](continuous-coolant-v1-findings.md)
and all earlier failed/frozen studies remain unchanged.

Across six exposed profiles, three original FC fractions and two ambient
histories, the model retains all 36 conditions and four fixed refinement levels.
There is no optimizer reselection, resizing, physical data acquisition or
outcome-selected refinement. Carrier exhaustion shuts FC output off; the buffer
covers residual demand until its power or usable energy runs out. Drive
efficiencies follow delivered shaft load through a proved monotone map inverse.
No missing energy is supplied by an unmodeled source.

| Model inequality | PASS | FAIL | INDETERMINATE |
|---|---:|---:|---:|
| Exact requested shaft service | 2 | 18 | 16 |
| Continuous coolant maximum <= 355 K | 35 | 1 | 0 |
| Both inequalities | 2 | 19 | 15 |

These are conditional model comparisons. Exact service requires a proved zero
upper bound on unmet shaft energy; no engineering mission tolerance is invented.
An interval containing zero and positive unmet energy stays indeterminate.
The largest unmet-energy upper bound is about 7.52% of requested shaft energy
in the authored reversal profile. The native-light 0.4-fraction case exhausts
its buffer and has 41.28–58.48 kJ of unmet shaft energy. All three constant-300s
cases exhaust usable carrier energy; original inventories are never exceeded.

The hot constant-300s, full-rating condition reaches a continuous maximum
enclosure of 355.549646–355.836349 K, above the authored 355 K limit.
Six falling-profile conditions are provably cooler than their required-demand
comparators, but all six fail requested shaft service. Thirty other temperature
comparisons overlap. Lower heat under power shortage cannot be used as proof
of completing the requested mission.

Four temperature widths meet the frozen 0.05 K diagnostic; **32 remain
unresolved**. All 36 unmet-energy widths meet the separate 1% of requested
energy diagnostic. These width results neither alter the inequalities nor
establish physical accuracy. The original fixed meshes and thresholds are retained.

The primary Decimal60 computation covers 156,060 source-case/level cells and
312,120 thermal updates. A Decimal80 cross-check passes 3,060 scalar-interval
containments, using separate interval arithmetic, rational map extrema and the
parent's independently implemented exponential. It **shares the new dispatch,
inventory, monotonicity and inverse recurrence**: this is a limited arithmetic
check, not an independent full model implementation or formal certificate.

Verification also includes 20 authored T2 controls per Python runtime, four
exact-byte phase replays across Python 3.11/3.12 with sockets and DNS denied,
3,420 exact-rational grouped readback predicates and 1,224 CSV endpoint
readbacks. Eight in-memory result forgeries and three FND-01 envelope forgeries
are refused. Six new FND-01 artifacts retain payload hashes and limits.
Native checks retain 28 unit tests, all 3,536 sizing ledgers, pilot/main replays,
analysis/diagnostics/export checks and 45 native FND-01 envelopes with 34 linked
arm bundles. All prior non-navigation source/outcome files are preserved.

The [canonical analysis](delivered-coolant-analysis-v1.0.1.json),
[table](delivered-coolant.csv) and [verification receipt](delivered-coolant-verification.json)
provide exact bounds and checks. A [metadata addendum](delivered-coolant-analysis-count-addendum.json)
corrects the first readback count from 3,780 to 3,420; the original report is
retained and scientific outcomes, frozen code and CSV are unchanged.

Actual component maps, cooling calibration, idle/startup effects, electrochemistry,
fuel starvation dynamics, thermal derating, aircraft mass/load feedback and full
installation/rating checks remain unvalidated or unmodeled. These are prescribed
shaft scenarios, not completed aircraft flights. Existing Storage Guard measured
15.4 GiB free versus 34.0 GiB required: no installation, copied source export or
fresh-install proof was attempted. No publication or operating authority follows.
