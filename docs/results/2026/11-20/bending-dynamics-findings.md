# First flapwise frequency and the limit of quasi-static response

The [dynamic successor](../../../../successors/bending-dynamics-v1/README.md)
adds distributed transverse kinetic energy to the same fixed radial geometry,
rigidity, mass and centrifugal tension. All eight old source roles remain at
0/1500/3000rpm, including the three old outside-domain cases. Five inherited
cards plus one conditional published numerical reference give six cards,
17 distinct operator/speed pairs and26source-speed views. Shared operators do
not turn different old aerodynamic load roles into new frequency observations.

The [derivation](../../../../successors/bending-dynamics-v1/derivation.md) gives
`lambda1 >= 1/D + Omega²*(1+r0/L)`, where D is an exactly integrated compliance
trace. Nested dimension2/4/6polynomial Ritzspaces give upper bounds. Every
finite Ritzlower endpoint is a finite-space quantity, **not** a continuum lower
bound. The primary uses exact moments and forward LDLelimination; the separate
audit uses15node exact interpolatory quadrature and reverse elimination.
All51finite brackets and648matrix entries agree. No exact continuum eigenvalue
or physical frequency uncertainty interval is claimed.

The lower bound exceeds Omega² at every spin. Thus one-per-revolution forcing
is below the first mode in this written uncoupled flap model. This excludes a
first-mode pole, but does not certify small dynamic error or general rotor
stability. The particular harmonic response and the static response to the
same spatial force have sharp worst-load relative error in stiffness-energy
norm `nu²/(lambda1-nu²)` below that first mode. The eigenvalue bounds enclose
this operator norm; they do not identify an old aerodynamic load's actual error.

All468authored order/budget roles remain:

| Outcome | Roles |
| --- | ---: |
| Uniform energy-error budget certified | 264 |
| Uniform budget refuted by a first-mode worst-load bound | 101 |
| Uniform budget unresolved | 1 |
| Excitation not below the first mode | 102 |

Of the264certificates,213are exact zero-forcing-frequency identities retained
in the matrix. The remaining51are positive-frequency roles at nu=Omega/10:
all17spinning source views meet all three1%/5%/10%budgets. At nu=Omega all
51spinning view/budget roles refute the uniform budget, including10%, despite
remaining below the first mode. At nu=Omega/2,50roles refute and one remains
unresolved: the old outside-domain `thin_outer_half`,1500rpm,10%budget, with
an error-norm interval spanning approximately0.0724to0.1582. A refutation says
some spatial load exceeds the budget; it does not say every load does. The
2/rev and4/rev roles are outside this below-first-mode error formula, without
claiming exact resonance, instability or a higher-mode response bound.

For the inherited uniform card, the corrected outward first-frequency bounds
in Hz are:

| Spin | Continuum lower | Continuum upper |
| --- | ---: | ---: |
| 0rpm | 24.011179 | 24.371016 |
| 1500rpm | 35.650822 | 37.933578 |
| 3000rpm | 57.916444 | 62.425130 |

The upper and lower are different model certificates. Their gap is retained;
the48bisections make the finite Ritzroot narrow, not the continuum bracket.
The [canonical operator table](bending-dynamics-operators-v1.0.1.csv) retains
exact rational eigenvalue bounds and dyadic frequency endpoints.

The selected [NASA-CR-189212Table4](https://ntrs.nasa.gov/api/citations/19930005610/downloads/19930005610.pdf)
is a published numerical comparison, not an experiment. Its printed first-mode
analytic/SAPNEWfrequencies at0/1000rpm are compared using exact printed E,I,m,L
and an explicitly authored zero root offset: the selected notes do not state
offset. All three source modes remain in the
[normalized source table](../../../../successors/bending-dynamics-v1/source-table.json),
but only the first is newly bounded. Three of four declared0.005Hz half-digit
printing boxes overlap the model bracket; the nonrotating SAPNEWbox around
16.12Hz is disjoint from[15.828588,16.065798]Hz. No inertia replacement or
parameter fit repairs the discrepancy. Printing boxes are not metrology, and
overlap does not reconstruct hidden source inputs. Official metadata/PDF text
were read; binary-body hashing, visualization and independent source/rights
review remain pending after a screenshot cache failure.

The standalone reader found an inward rounding defect in the first operator
presentation: its six-decimal upper column used floor. The separate
[presentation1.0.1successor](../../../../successors/bending-dynamics-v1/presentation-v1.0.1/README.md)
corrects all17display entries upward by0.000001Hz. The original analyzer,
analysis,operator CSVand FNDartifact remain preserved to reproduce the defect.
All exact scientific bounds, matrices, decisions and source comparisons are
unchanged; the other six tables were already outward/consistent. The correction
report and corrected operator CSVare canonical for this display; the first
analysis operator view and first operator artifact are superseded for that field.

The [Ritz](bending-dynamics-ritz.csv), [source views](bending-dynamics-views.csv),
[decisions](bending-dynamics-decisions.csv), [source comparisons](bending-dynamics-source-comparisons.csv),
[matrices](bending-dynamics-matrices.csv) and [sections](bending-dynamics-sections.csv)
complete the canonical seven-table matrix:1,221rows/8,277cells. A standalone
standard-library reader imports neither solver. It rebuilds all source/card
links and648matrix entries, checks51Ritzbrackets with exact principal minors,
and reconciles every decision and canonical CSVcell, including the correction.

Twenty-four analytic controls pass on each Python3.11/3.12runtime; the study and
audit each replay exactly on both. Twelve complete-report corruptions are
refused. Eight original derived FNDartifacts plus two corrective artifacts have
30generic tamper refusals;three source/domain graph and three correction-semantic
corruptions are also refused. The original erroneous display artifact is retained
as noncanonical evidence, not silently rewritten. The
[owner receipt](bending-dynamics-verification.json) binds checks and preservation.

Seven native commands preserve28unit tests per runtime,272pilot/3264main runs,
all3,536sizing ledgers and45old FNDenvelopes. The original buffer2%hypothesis
remains unsupported and empirical SAFinference remains inconclusive. All prior
static results, exclusions, failures and151old width diagnostics remain intact.

This is an infinitesimal constant-spin uncoupled flap model, with unextended
prestress. No damping,start-up transient,in-plane/Coriolis or gyroscopic coupling,
shear/rotary inertia,aerodynamic feedback,physical load/error calibration,
material life,rotor stability,native/consumer or aircraft admission follows.
Actual load spectra,geometry/material/support metrology and compatible dynamic
measurements remain prerequisites for physical validation. Storage Guard reported
3.4GiB free against34GiB required;no environments,dependencies,large builds,
source-tree copies,hardware,publication or recovered-laptop merge were made.
Gitless source export and fresh-install proof remain pending. The portfolio
goal remains active.

External scientific identities:

- Freeze: `c4a38b0332b72183fda7373af45795c20bb4cac55e1ac50aa8ed1fb47832cb63`
- Study: `64e69c2f635101ac7941a75fb91c6b89207f1ddb5062fe9ff6f297fde78797cc`
- Audit: `bf8c8b7e224bbba16e21e24ca286cc05059c0267c2c8b79f0ac42d4148226cca`
- Presentation freeze: `68d27ce35e5c48d2fcf1f08831210d4062ec68f8028d02fd4f4a0611a16773c6`
- Presentation correction: `cea743cf89343dd847c3ee5bea938b424082f34397722068233c68b23ba198b7`
