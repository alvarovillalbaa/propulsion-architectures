# First-frequency contrasts for the two continuous operators

Status: full audit and both exact cross-runtime replays pass.

The [continuum-spectrum successor](../../../../successors/continuum-spectrum-v1/README.md)
compares the source reference-dead-load and displaced-radius two-field
operators. Its [derivation](../../../../successors/continuum-spectrum-v1/reference.md)
adds continuous energy/residual bounds and an analytic second-eigenvalue
lower bound. The saved12-per-field vectors are rational trial generators,
not exact continuum eigenvectors. Source static errors,whole-cell residual
errors and midpoint quadrature allowances enter before the Temple bound.

The audit passes1,090 checks for36 pairs,72 first-frequency enclosures and144
refinement records. Twenty-seven nonzero-spin contrasts exclude equality
and prove an increase within the stated continuum models. The nine zero-spin
contrasts have exact identity. Source static errors,midpoint energy allowances
and whole-cell differential residual bounds are included. This resolves the
parent's matrix-only/continuous-model distinction without changing a source
equilibrium or physical input.

For central nu=1/3 and45degree root pitch,the following intervals use exact
rational outward rounding to six decimals. A ppm is1e-6 of frequency.

| Authored RPM | Continuum frequency change (ppm) | Source static screen |
| --- | --- | --- |
| 0 | [0.000000, 0.000000] | PASS |
| 1200 | [0.044851, 0.063152] | PASS |
| 6000 | [30.021784, 33.753345] | PASS |
| 12000 | [405.680892, 443.330084] | FAIL |

The increase upper bound is below538.788ppm across all36 authored conditions,
or35.576ppm within the27 static-screen passes. Those are relative continuum
model bounds,not physical accuracy or uncertainty. The
[numerical summary](continuum-spectrum-numerical-summary.json) records complete
denominators,the envelope of paired changes and the maximum relative width
of individual frequency enclosures.

The groups have different meanings:27 nonzero-spin increases include all
nine12,000RPM static-screen failures. Among the27 source static passes,
18 are nonzero-spin conditions and nine are zero-spin identities. None of
those classifications admits a physical dynamic amplitude,material allowable
or operating state. All source cases and earlier finite results were exposed;
there is no new measurement,fit,holdout or independent confirmation.

The audit reconstructs every proof,checks exact scalar inequalities and
compares108 nominal flux-shooting roots at two RK4 resolutions. Shooting is a
numerical control,not a certified point frequency. The shared directed scalar
kernel,source static proofs,section and operator/derivative derivation remain
trusted;there is no independent formal checker. The source's earlier failed
versions and first outcomes remain immutable.

Artifacts and verification:

- [Cases](continuum-spectrum-cases.csv):36 paired continuum contrasts and
  inherited static screens,including exact zero-spin identities.
- [Models](continuum-spectrum-models.csv):72 first-frequency enclosures in
  Hz and dimensionless eigenvalues;no exact point values are assigned.
- [Refinements](continuum-spectrum-refinements.csv):144 energy/residual/gap
  records,including36 analytic zero-spin records. The other108 integrate
  continuous bounds. Two resolutions concern one operator,not new samples.
- [Flux controls](continuum-spectrum-controls.csv):108 nominal numerical
  roots and terminal determinants,explicitly not certified point values.
- [Exact readback](continuum-spectrum-exact-readback.json) checks rational
  norms,error allowances,gaps,Temple inequalities,intersections,units and
  matched ratios. The [rounded table](continuum-spectrum-rounded-findings.json)
  binds the displayed rows and exact outward rounding.
- [Development](../../../../successors/continuum-spectrum-v1/development.json):
  18 controls pass per existing3.12.14/3.11.16 runtime. Distinct constant and
  manufactured vector rods have known spectra;the preseal import failure
  remains recorded. No registered continuum case was evaluated before sealing.
- [Scientific refusals](continuum-spectrum-forgeries.json):twelve altered
  selected-case reports receive structured rejection after a pristine audit
  passes. Both models and proof/control refinements rerun;the complete audit
  of36 cases is separate.
- [Native checks](continuum-spectrum-native-checks.json):28 tests,3,536 sizing
  ledgers,pilot/main replay,analysis,diagnostics,export consistency and45
  prior FND records pass. This does not execute a copied source export.
- [FND integrity](continuum-spectrum-fnd.json):one new audit envelope and
  three tamper denials pass using existing3.12 dependencies only. Integrity
  validation does not validate mathematics,physics or operating authority.
- [Primary replay](continuum-spectrum-primary-replay.json) reproduces the
  first study bytes on3.11 while the original audit runs. Only that concurrent
  audit's claim/result are excluded from its metadata snapshot. The
  [combined replay](continuum-spectrum-replay.json) passes both study and audit
  byte comparisons. The [owner verification](continuum-spectrum-verification.json)
  records full17-file hashes,sizes and string nanosecond timestamps preserved
  through final audit replay.

The [source contract](../../../../successors/continuum-spectrum-v1/source-contract.json)
pins270 raw reused files and the
[freeze](../../../../successors/continuum-spectrum-v1/freeze.json) binds12 local
files. Earlier failed feedback versions,scalar proofs,replay failures and
first outcomes remain unchanged. Reusing those inputs is not new confirmation.

Physical calibration,material identification,higher-mode localization,
restrained warping/inertia,flap/lag/gyroscopic and aeroelastic coupling,root
compliance,forcing,damping,qualified strength/fatigue and full rotor stability
remain open. AE-05 receives no new stress history or fatigue calibration.
There is no flight or control authority. Failed Storage Guard at20.6GiB free
versus34GiB required limits this work to bounded stdlib computation and
existing read-only runtimes;there is no installation,source export,fresh-
install proof,branch,commit,push,PR,deployment or physical operation.

