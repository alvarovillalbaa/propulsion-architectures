# Published static sweeps expose limits of low-RPM coefficient proxies

The [registered local comparison](../../../../successors/uiuc-static-v1/README.md)
now retains all 48 published static rows from three metadata-selected UIUC
sweeps. Both lowest RPM levels calibrate the two fixed models in each sweep;
the remaining 14 levels evaluate them. No curve, row, threshold or model was
selected after the payload was acquired. Source-index metadata and broad
published RPM trends were already exposed before registration.

Neither constant nor RPM-linear coefficients meet the authored 5% maximum
relative-error diagnostic in both thrust and power channels for any of the
three propeller labels. A line improves three channel maxima, worsens two and
ties one. More parameters do not provide a consistent improvement here.
These are descriptive errors against published serialized coefficients, not
measurement-uncertainty tests or a failure of the measured propellers.

Read the [theory](../../../../successors/uiuc-static-v1/reference.md),
[exact analysis](static-propeller-analysis.json), [12 channel metrics](static-propeller-metrics.csv),
[all predictions](static-propeller-predictions.csv) and [verification receipt](static-propeller-verification.json).

## Fixed coefficient-prediction result

Each bracket rounds the maximum absolute relative error outward to 0.001
percentage point. There are two calibration rows and 14 evaluation rows per
sweep. The same calibration rows enter both models; CT and CP are fitted
separately. Repeated RPM groups would remain together under the frozen rule.

| Curve | Model | CT maximum error, % | CP maximum error, % | Both within 5% |
| --- | --- | --- | --- | --- |
| apce_10x5 | constant | [7.142, 7.143] | [2.185, 2.186] | False |
| apce_10x5 | linear | [18.452, 18.453] | [2.185, 2.186] | False |
| apce_10x7 | constant | [12.993, 12.994] | [7.495, 7.496] | False |
| apce_10x7 | linear | [11.425, 11.426] | [4.419, 4.420] | False |
| apcsf_10x7 | constant | [11.799, 11.800] | [15.056, 15.057] | False |
| apcsf_10x7 | linear | [1.262, 1.263] | [17.998, 17.999] | False |

One of six constant channel diagnostics passes, versus three of six linear
channel diagnostics. No common curve/model passes both. The Slow Flyer line
reduces thrust-coefficient error strongly while increasing power-coefficient
error. Consequently a thrust-only adequacy claim would hide a failed shaft-
power relation. This comparison does not identify the physical cause of either
coefficient's RPM dependence or establish a universal fitting law.

For a worked example, the 10x5 Thin Electric row at 6708 RPM reports CT=497/5000.
The constant predicts 923/10000, giving relative error -1/14. The fixed line
predicts 24137/205000 and gives relative error 3760/20377, about +18.453%.
Both use the same two low-RPM observations. Their numerical difference is
preserved rather than corrected with the evaluation row. No extrapolation is
clipped and every prediction in this matrix stays positive.

## Static figure of merit is a different quantity

For each published coefficient pair, the ideal uniform static disk gives
`FM=sqrt(2*CT³/(pi*CP²))`. This follows by substituting the matched coefficient
definitions into `Pideal=T^(3/2)/sqrt(2*rho*A)` with `A=pi*D²/4`. Density,
diameter and rotational speed cancel; actual environmental density, measured
diameter and absolute N/W values are not invented. The derivation and source
conventions are explicit in the reference.

| Curve | Rows | Calibration | Evaluation | Static FM range |
| --- | --- | --- | --- | --- |
| apce_10x5 | 16 | 2 | 14 | [0.589, 0.660] |
| apce_10x7 | 16 | 2 | 14 | [0.448, 0.600] |
| apcsf_10x7 | 16 | 2 | 14 | [0.622, 0.648] |

These range endpoints enclose all pointwise 1e-12 arithmetic brackets and
are outward-rounded again to 0.001. All 48 numerical upper bounds are below
one. They are not measurement or physical uncertainty intervals. At static
advance ratio J=0, the separately defined propulsive efficiency `J*CT/CP` is
zero despite nonzero thrust and shaft power. FM is neither that efficiency nor
a motor, inverter or fuel-to-shaft efficiency. Comparing unmatched RPM ranges
does not establish a specimen-level propeller ranking.

## Source identity and numerical evidence

Three successful, nonredirected GETs acquired 1,161 raw bytes total. Each file
has 16 rows, distinct raw hashes and original line IDs. There were no retries,
archive downloads, replacement curves or digitized performance plots. The
task-owned transfer directory and bounded temporary index file were removed.
UIUC Volume 1 Version 3 is the declared source; corrected online data are used
without importing older thesis tables. The published source definition and
methods context were inspected, including a visual check of the coefficient
equations on PDF page 7. No paper or geometry archive is copied into the study.

The primary path uses exact Fraction parsing and centered OLS. The independent
path uses integer rational pairs, two group means, a different arctangent
identity for pi and integer bisection instead of integer square root. It
reconstructs 48 rows, six calibration rows, 42 evaluation rows, 96 row/model
predictions, 168 evaluation coefficient errors, 48 FM brackets and 12 metric
groups. It imports no primary model or study. Both share the written source
semantics and equations; arithmetic agreement is not independent physics.

Twenty-eight pre-data controls pass per Python 3.11/3.12 runtime, including
replicate-group weighting, split isolation, exact diagnostic boundaries,
negative predictions, unclamped FM above one, bounded numeric input and
independent root/pi constructions. Four exact study/audit replays pass, as do
12 complete-report corruption refusals and 36 FND tamper refusals. Nine artifact
and three dataset envelopes bind all 48 source-row identities and the fixed split.

The native 28 units per runtime and complete verifier still pass, retaining
272 pilot plus 3264 main scheduled attempts and 3536 accounted sizing ledgers.
Earlier mechanics, material, energy/thermal, root-inertia, failed and corrected
lineages remain unchanged. The workspace receipt checks all 24 repository
identities and protected file bindings, including the historical helper relocation.

## Limits and next work

The [UIUC database](https://m-selig.ae.illinois.edu/props/propDB.html) supplies
published wind-tunnel measurements, not a new local campaign. Its citation and
copyright are retained; redistribution rights remain unresolved. The manifests
therefore assert no allowed uses and require redistribution review. No raw data
or code is published by this task.

Sweep rows and product labels do not authenticate independent specimens or lots.
All acquired values are now locally exposed. No per-row covariance, calibrated
measurement coverage, dynamic forcing, actual density/geometry or forward-flight
map is reconstructed. Static coefficients supply no spanwise load distribution,
material properties, blade stress, fatigue life or rotor operating authority.
The hypothetical structural geometry and sourced partial material card remain
separate from these commercial propeller labels.

Storage Guard reports 14.9 GiB free versus 34 GiB required. The explicitly
storage-gated EN05 576-slot capture remains unexecuted; this bounded 8 MiB
standard-library study does not substitute for it. No installation, environment,
source export, fresh-install proof, hardware or recovered-laptop merge occurs.

Next: characterize geometry and environmental/metrology boundaries, then register
an aerodynamic model and genuinely separated conditions or specimens. These
same 48 exposed rows cannot become a fresh confirmatory holdout. Integrating
thrust demand into a powertrain or material model still requires a compatible,
source-bound physical interface. The full research objective remains active.
