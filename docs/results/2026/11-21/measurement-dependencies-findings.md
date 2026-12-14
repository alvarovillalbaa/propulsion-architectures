# Shared dependencies in propeller coefficient sensitivity

Last updated: 2026-11-21

The retained UIUC cohort now has a source-bound reduction-dependency study:
all nine curves, 154 rows and 568 numeric lexemes remain. Across eight authored
factor boxes, 530 of 1,232 signed sensitivity roles have strictly wider efficiency
intervals when marginal coefficient bounds lose their shared inputs. These are
conditional algebraic sensitivities, not calibrated measurement error bars.
No physical uncertainty admission is made for any role.

Read the [successor](../../../../successors/measurement-dependencies-v1/README.md),
[protocol](../../../../successors/measurement-dependencies-v1/protocol.json),
[derivation](../../../../successors/measurement-dependencies-v1/reference.md),
[source review](../../../../successors/measurement-dependencies-v1/source-review.json)
and [workspace receipt](../../../../../docs/results/2026/11-21/measurement-dependencies-verification.json).
The [study](../../../../successors/measurement-dependencies-v1/results/study.json)
and [audit](../../../../successors/measurement-dependencies-v1/results/audit.json)
retain every row, factor box, static case and signed negative-thrust role.

With rotation n and torque Q, derived shaft power is P=2*pi*n*Q. Substitution
into the coefficient definitions makes CP proportional to Q/(rho*n^2*D^5).
At fixed post-reduction torque, its rotation exponent is -2. Holding P fixed
instead is a different experiment; it would hide rotation's effect in the
composed efficiency. A 1% rotation increase with the other reduced variables
fixed changes efficiency by exactly 100/101 in the new point control.

The following intervals are normalized efficiency factors, rounded outward.
Each isolated input has an authored +/-0.1% box; the joint example gives
all six corrected reduced variables independent +/-1% boxes.

| Authored variation | Shared-factor efficiency range | Marginal-coefficient outer relaxation |
| --- | --- | --- |
| Rotation only, +/-0.1% | [0.9990009990, 1.0010010011] | [0.9950129750, 1.0050130251] |
| Density only, +/-0.1% | [1, 1] | [0.9980019980, 1.0020020021] |
| Diameter only, +/-0.1% | [1, 1] | [0.9900498304, 1.0100501705] |
| All six, +/-1% | [0.9607881580, 1.0408121621] | [0.8187252945, 1.2214109014] |

The outer relaxation permits incompatible shared-input corners. Its extra width
is not additional measured noise, and neither interval is a confidence region.
The factor boxes do not come from the paper's reported RPM fluctuation.

Density and diameter cancel only at fixed corrected velocity, thrust, torque
and rotation. Actual velocity and thrust have further reduction dependencies.
A separate uncorrected Pitot proxy retains pressure/temperature effects through
velocity and is explicitly excluded from the source-row calculations. It shows
why the cancellation cannot be promoted into immunity to raw measurement error.
The complete inflow, wall, fixture and calibration chain remains unpropagated.

Four exact HTTPS bodies total 4,491,786 bytes: the 18-page
[2011 methods paper](../../../../successors/measurement-dependencies-v1/source/methods2011.pdf),
the four-page [2015 fixture correction](../../../../successors/measurement-dependencies-v1/source/fixture2015.pdf),
the current Volume1 index and its release notes. Methods pages 6–7 and correction
pages 1–2 were visually inspected. The selected nine exact data links match;
the earlier raw tables are reused in place and were not fetched again.
The index's group annotation [1] is not a specimen or run-date certificate.
The corrected online lineage supersedes thesis values; no correction is reapplied.
Index note6 wording differs from the paper's explicit power equations under
the stated torque-coefficient convention. Both statements remain documented.

Acquisition order, fluctuation and correction assumptions provide context,
without supplying source-bound joint calibration/correction inputs or per-row
covariance. Arithmetic success therefore leaves physical error coverage,
specimen correspondence, causal RPM/material attribution and native-map
admission unresolved. Source authenticity beyond retrieved HTTPS bytes and
redistribution rights remain unverified; retention is local analytical evidence.

The matrix includes 784 positive-thrust advancing, 64 signed negative-thrust
and 384 static-zero model roles. Exact serialized J*CT/CP remains separate
from printed eta. A multiplicative zero-static-velocity model cannot represent
an unknown nonzero flow offset or establish static-flow accuracy.
Separate arithmetic enumerates 140 distinct factor corners, rebuilds all
source lexemes and checks every signed output and proxy root. It shares source
conventions, IO and the frozen review; it does not independently prove the
review's semantics or the apparatus physics.

The [analysis](measurement-dependencies-analysis.json) binds five lossless tables:
[568 source values](measurement-dependencies-source.csv),
[1,232 roles](measurement-dependencies-roles.csv),
[eight factor cards](measurement-dependencies-factors.csv),
[three proxy cases](measurement-dependencies-proxy.csv) and
[nine index links](measurement-dependencies-links.csv): 1,820 rows and 22,651 cells.
Twenty-four small controls per runtime, four exact study/audit replays,
16 complete-report corruption refusals and six derived FND01 artifacts with
18 structured tamper refusals pass. Native 28 tests per runtime, pilot/main
replay, analysis, 3,536 sizing ledgers, 30,400 Decimal diagnostic intervals
and 45 original FND01 envelopes also pass. Earlier failures remain unchanged.

The original PDF text extraction emitted two marked-content warnings; selected
relevant pages were visually checked. The first generic curl metadata output
was truncated by its certificate text; returned output, headers, body and
visible transfer fields remain. Later requests used bounded metadata. No request
was retried and neither limitation is hidden as complete extraction evidence.

No new measurement, hardware, installation, environment, branch, commit, PR,
publication or recovered-laptop merge occurred. Fresh source export/installation
remain storage-gated. The next empirical requirement is a source-bound joint
raw-signal, calibration and correction record with intended-use tolerances;
these sensitivities cannot supply it. Physical validation and operating
authority remain absent, and the portfolio goal stays active.
