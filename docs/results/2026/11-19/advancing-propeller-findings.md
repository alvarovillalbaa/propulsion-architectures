# AE03: advancing propeller efficiency needs its measured support

Six retained UIUC sweeps supply 106 published coefficient rows, including eight
with negative thrust. All 98 positive-thrust/power points have more printed
shaft-power coefficient than the ideal axial-disk comparator. All 106 published
efficiency values are compatible with the stated half-last-decimal rounding
hypothesis. This is consistency of printed numbers, without calibrated
experimental uncertainty or new measurements.

The [protocol](../../../../successors/advancing-propeller-v1/protocol.json),
[source review](../../../../successors/advancing-propeller-v1/source-review.json),
[six exact requests](../../../../successors/advancing-propeller-v1/requests.json)
and [derivation](../../../../successors/advancing-propeller-v1/reference.md)
were locally frozen before acquisition and complete processing. The selected
tables had already been opened for format/scope review. This is descriptive
source analysis, without an untouched holdout or independent experimental
replication. Earlier static fits, source geometry and mechanical/material
studies remain unchanged.

## Source boundary and propulsive quantities

[UIUC Volume 1, version 3](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
distinguishes static sweeps from wind-tunnel-on advance-ratio runs. The
[2015 correction note, equations 1–7](https://m-selig.ae.illinois.edu/props/volume-1/uiuc-props-wind-tunnel-correction-new.pdf)
defines J=V/(nD), CT=T/(rho n²D⁴), CP=Pshaft/(rho n³D⁵) and eta=J CT/CP.
Here n is revolutions per second. The online tables incorporate updated fixture
corrections; this analysis does not apply a second correction.

For the same three nominal propeller labels as the earlier static comparison,
selection uses the lowest and highest listed RPM. Six exact direct GETs retain
3,588 bytes: all HTTP 200/curl 0, without redirects, retries, substitutes or
additional fetches. The [acquisition record](../../../../successors/advancing-propeller-v1/results/acquisition.json)
binds every source body and selected response header. Temporary transfer files
were removed. Public access does not establish redistribution rights; those
remain unresolved. File labels do not authenticate a physical specimen, its
geometry revision or actual per-point RPM and environmental conditions.

The shaft-to-propulsive quantity is TV/Pshaft. At static V=0 it is zero even
when thrust and shaft power are positive. The old static ideal-disk figure of
merit is a separate quantity. No electrical-to-shaft or fuel-to-shaft efficiency
is supplied by these new tables, and no old architecture receives an invented
propulsive-efficiency map.

Every signed source row and original line locator remains in the
[point table](advancing-propeller-points.csv). Eight rows with CT<0 and CP>0
stay outside positive-thrust propulsive comparisons; their negative eta values
are not ordinary positive-thrust efficiencies. They are not silently removed
or relabeled as wind-turbine operating points with recovered shaft energy.

## What the printed coefficients and interpolants show

The published eta column and J CT/CP from printed inputs differ because the
table rounds each column. Independent closed half-last-decimal boxes for the
four tokens give a compatible intersection in all 106 rows. The largest exact
absolute recomputation residual is 47/6000, approximately 0.007834; it occurs
in the signed data. No source value is corrected or replaced. These boxes are
a stated rounding hypothesis, without statistical independence or measurement
coverage claims.

Declare CT and CP separately affine between their printed J samples. The
resulting eta=J CT/CP is rational, so its maximum need not occur at a measured
coordinate. Restrict its domain to CT>=0 and CP>0, clipping at exact CT zeros.
Of 100 source cells, 96 retain an admitted domain and four are wholly outside
positive thrust. The [cell table](advancing-propeller-cells.csv) preserves them.

| Curve and labeled RPM | Rows | Maximum location in declared interpolant | J, outward | eta, outward |
|---|---|---|---|---|
| apce_10x5_4005 | 16 | INTERIOR_OF_CELL | [0.46078680, 0.46078681] | [0.62832883, 0.62832884] |
| apce_10x5_6710 | 16 | INTERIOR_OF_CELL | [0.47782318, 0.47782319] | [0.66592690, 0.66592691] |
| apce_10x7_4007 | 17 | INTERIOR_OF_CELL | [0.59632407, 0.59632408] | [0.68101677, 0.68101678] |
| apce_10x7_6531 | 17 | OBSERVED_SUPPORT_BOUNDARY | [0.44000000, 0.44000000] | [0.67250000, 0.67250000] |
| apcsf_10x7_3008 | 16 | INTERIOR_OF_CELL | [0.58182245, 0.58182246] | [0.70726083, 0.70726084] |
| apcsf_10x7_6014 | 24 | SOURCE_KNOT | [0.64600000, 0.64600000] | [0.74786923, 0.74786924] |

These are maxima of authored interpolants over each observed support, not
estimates with physical confidence bounds. The high-RPM 10x7 Thin Electric
file ends at J=0.44 while its interpolant still rises. Its lower tabulated
maximum therefore does not establish worse peak performance than the low-RPM
curve. No extrapolation to its missing peak is admitted. Conversely, more
numerical digits or a certified interior stationary point do not identify
the physical peak between measured samples. Different observed J supports
and run conditions prevent a controlled causal RPM comparison here.

For CT=aJ+b and CP=cJ+d, the derivative numerator is
D=acJ²+2adJ+bd, with D'=2a CP. Positive CP makes the sign of D' constant.
Thus endpoints plus any strictly decreasing-D zero exhaust maxima in each
cell; a dense grid is unnecessary. Five interior local-maximum certificates
are retained, of which four win globally. The source-knot global maximum has
two equivalent adjacent-cell endpoint records; it is one location. Root
brackets are at most 2^-48 wide. The [curve table](advancing-propeller-curves.csv)
retains exact bounds and gains over sampled ratios, including both exact zeros.

## Ideal disk comparison and verification

The stated steady, incompressible, unbounded, axial, no-swirl disk model gives
CPideal=CT[J+sqrt(J²+8 CT/pi)]/2 for nonnegative J and positive CT. Its momentum
basis is explained by [NASA](https://www.grc.nasa.gov/www/k-12/airplane/propanl.html).
Every admitted printed point has CP-CPideal>0; the smallest arithmetic lower
bound exceeds 0.00695912. No calibrated physical violation, profile/induced/swirl
loss partition, tunnel correction or material property is identified. The
ideal comparator is not a new aerodynamic prediction of the actual blade.

The primary uses exact rational tokens, Machin-series pi, integer square-root
bounds and rational derivative bisection. A separate audit imports no primary
model or study code. It parses through Decimal, builds rounding corners and
clipped domains independently, solves stationary quadratics with Decimal 110
and uses Decimal 160 Gauss-Legendre pi for the disk comparison. It checks all
106 rows, 100 cells and every global maximum against exact certificates.
The finite Decimal comparison floor is 1e-90 for arithmetic only; it supplies
no experimental tolerance. The written derivation remains shared and authored,
without a formal proof-assistant claim.

Study and audit replay byte-for-byte in Python 3.11 and 3.12, four phase replays.
Seventeen exposed algebra/domain controls pass per runtime, and twelve complete
report corruptions are refused. Twelve FND artifact envelopes and six dataset
manifests bind 106 source-row locators with 54 structured tamper refusals.
Locators are table rows, without a count of independent physical specimens.
Every reported aerodynamic quantity has unit 1; source labels retain their RPM
meaning separately. The native 28-test suites pass in both runtimes and native
verification accounts for all 3,536 original sizing ledgers unchanged.

The [verification receipt](advancing-propeller-verification.json) records
exact tables, source hashes and preservation. Next, obtain compatible specimen,
diameter, geometry, environment and metrology records, together with supported
off-design domains and uncertainty, before aerodynamic load, material or
mission coupling. No flight, hardware, publication or operating authority
follows. Storage Guard still prevents source-tree copies, fresh installation
and large resource use. Recovered-laptop data remains unmerged, and the full
research goal remains active.
