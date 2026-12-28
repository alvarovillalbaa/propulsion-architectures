# AE03: published chord profiles need explicit geometry correspondence

Six retained geometry files provide 207 source stations for three nominally
matching UIUC/APC labels. None of the three piecewise-linear chord profiles is
identical over the common span. The required combined uniform discrepancy
allowances are 0.03774, 0.03674 and 0.04502 in c/R; all maxima occur at r/R=1.
Signed section-chord integrals differ by about 4.70–5.34%, while absolute
differences are larger because each pair crosses once. These describe the
serialized representations, without identifying physical error or design change.

The [original protocol](../../../../successors/geometry-source-v1/protocol.json),
[source review](../../../../successors/geometry-source-v1/source-review.json),
[exact requests](../../../../successors/geometry-source-v1/requests.json) and
[derivation](../../../../successors/geometry-source-v1/reference.md) retain the
scope and source exposure. The [corrective protocol](../../../../successors/geometry-source-v1.0.1/protocol.json)
records a source-format deviation without changing any comparison rule.

## Sources and first admission outcome

[UIUC Volume 1, version 3](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
describes some geometries as approximately digitized. Its three selected files
each supply 18 normalized radius/chord/beta rows. [APC's geometry index](https://www.apcprop.com/propeller-technical-data/)
links current PE0 files with 51 stations each, explicit 5 inch radius, two
blades, version v2025-1001 and simulation date 02/24/2026. APC defines chord and
twist using mold LE/TE parting lines. The simple UIUC beta header does not
establish the same angle datum. No physical twist-error comparison is admitted.

All six tables were browser-exposed during format review before local freezing;
this is a descriptive source comparison, without an untouched holdout. Six
subsequent exact direct GETs retained 35,358 bytes, all HTTP200/curl0, without
redirects, retries, archives or substitute files. The
[acquisition record](../../../../successors/geometry-source-v1/results/acquisition.json)
binds every raw body and selected response header. Temporary transfer resources
were removed. Source redistribution rights remain unresolved.

The original frozen parsers assumed data immediately followed the APC units
line. All three actual files have one blank separator there, causing three
grammar refusals and three unavailable pair slots. The
[original study](../../../../successors/geometry-source-v1/results/study.json)
and its audit remain unchanged; their PASS status means exhaustive recorded
slot processing, with **zero numerical pair comparisons**. Four exact original
phase replays reproduce those refusals rather than proving chord agreement.

Version1.0.1 was frozen before the first admitted comparison. Separate ephemeral
views accept zero or exactly one blank separator in that location, retain all
raw bytes and restore original source-line IDs. APC's first data row remains
line29 and the removed separator is line28. Multiple leading separators remain
refused. No new GET, raw copy, numerical kernel, source choice, interpolation,
metric or adequacy threshold was introduced.

## Continuous discrepancies and geometric moments

APC station/chord values are divided by its declared radius; UIUC supplies
r/R and c/R directly. The sole comparison span is **[0.15,1]**. The missing
inner UIUC span is not extrapolated. Both profiles are linearly interpolated
on the union of every retained station in this overlap: 179 union knots and
176 cells across the three pairs. These interpolants do not enclose the true
curved geometry or source digitization uncertainty.

| Pair | Max absolute c/R difference, exact | Equal allowance per source, exact | Signed integral difference %, outward | Absolute integral difference %, outward |
|---|---|---|---|---|
| APC10x5 Thin Electric | 0.037740 | 0.018870 | [5.342793, 5.342794] | [5.685592, 5.685593] |
| APC10x7 Thin Electric | 0.036740 | 0.018370 | [4.859182, 4.859183] | [5.178365, 5.178366] |
| APC10x7 Slow Flyer | 0.045020 | 0.022510 | [4.695463, 4.695464] | [5.112155, 5.112156] |

Percentages use the UIUC section-chord integral over the common span as the
denominator. All signs are APC minus UIUC. Equal positive/negative changes
cannot disappear from the absolute integral: each affine difference is split
at its exact interior zero. The continuous maximum occurs at a union knot;
in these files it is always the outer endpoint, where tip representation
therefore controls the uniform discrepancy requirement.

For example, UIUC10x5E ends with c/R=0.041. APC declares chord0.0163in at
radius5in, giving c/R=0.00326. Their exact endpoint difference is -0.03774,
even though the APC signed chord integral over the full overlap is larger.
This numerical discrepancy does not establish which representation is closer
to the tested blade. Source digitization, chord convention, tip location and
product revision require independent characterization.

If uniform bands around the two interpolants have radii epsilon_u and
epsilon_v, pointwise compatibility requires and suffices that their sum is at
least the maximum difference. The table's equal allowance is half that value.
These are **required allowances, not measured uncertainty estimates**. No
adequacy threshold, physical equivalence decision or error attribution follows.

The [source table](geometry-source-sources.csv) retains all 2,304 source numerical
fields, normalized values and original line IDs. The [knot table](geometry-source-knots.csv)
and [cell table](geometry-source-cells.csv) retain every difference and crossing.
The [summary](geometry-source-summary.csv) includes exact integrals of
`x^k*(c/R)`, k=0,1,2,3, for both profiles. They are useful geometric weights for
later models with identified aerodynamic laws. They are not projected disk
area, actual3Dsurface, thrust, torque, mass, inertia or strength. Manufacturer
footer density, weight, natural frequency and modulus are not transferred into
the old structural/material cards.

## Verification and next boundary

The frozen primary uses rational lexemes, affine coefficients and monomial
antiderivatives. The separate frozen audit uses Decimal-to-rational parsing,
barycentric interpolation and exact five-point Boole quadrature. It verifies
all 2,304 source numbers, 1,408 weighted chord integrals and 528 discrepancy
integrals, plus complete normalization, knots, crossings, extrema and reports.
The corrected slot driver and metadata construction are shared explicitly.
An audit check still passes when primary scientific functions are replaced
with refusals in memory; imports alone are not claimed as independent execution.

The admitted study and audit replay exactly in Python3.11and3.12, four corrected
phase replays. Twenty original algebra/grammar controls and four separator
controls pass per runtime. Twelve complete-report corruptions are refused.
Thirteen FND artifact envelopes, six dataset manifests and 57 structured tamper
refusals bind the source and results. The 207 row locators are geometry
stations, without a claim of 207 physical specimens.

Native 28-test suites pass on both runtimes. Native pilot/main replay and
verification account for all 3,536 sizing ledgers. Existing coefficients,
constant/linear model failures, mechanics, first outcomes and the historical
analysis-helper relocation remain unchanged. The
[verification receipt](geometry-source-verification.json) records complete
source and portfolio preservation.

The next scientific requirement is geometry and metrology tied to the actual
static-test specimens, together with compatible angle datum, airfoil polars,
environment and uncertainty. No old static curve is automatically assigned a
current manufacturer blade. This work establishes no new aerodynamic prediction,
material property, rotor qualification or operating authority.

Storage Guard remains below its reserve. Only bounded existing-stdlib work and
small source bodies were retained; no dependency/environment installation,
source-tree copy, fresh-install proof, hardware, publication or recovered-laptop
merge occurred. The wider research goal remains active.
