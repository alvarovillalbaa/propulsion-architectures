# Continuous-speed crossing counts and a separate analytic proof

The [new numerical successor](../../../../successors/blade-critical-speeds-v1/README.md)
counts and localizes harmonic crossings continuously over0..3000RPM in each
declared finite basis. All nine harmonic/FE cases and nine independent global-
polynomial spectra completed, with148 independent numerical checks and no
retained failures. No expected root count was prescribed. All bases found
zero1P, one2P and one3P crossing; no additional crossing was missed between
the earlier250RPM grid samples within these finite models.

| Reference | FE64 root estimate RPM | Crossing frequency Hz | Coarse continuum-model root enclosure RPM |
|---|---:|---:|---|
| 1P | None on0..3000 | — | No crossing on0..3000 |
| 2P | 895.779 | 29.859 | 827–1175 |
| 3P | 526.599 | 26.330 | 506–677 |

The coarse model enclosures/counts in the last column come from the separate
analytic followup below. They do not turn the fine numerical point estimates
or tiny arithmetic search brackets into rigorous continuum-localization bounds.
The point roots remain inside the old750–1000 and500–750RPM sign-change
intervals. The full [six-row mesh comparison CSV](blade-critical-speeds.csv)
retains estimates, frequencies and load overlaps.

The primary isolates all positive roots of `Kb-kappa*(h^2*M-G)` by signed LDL
inertia. The independent route whitens positive Kb and diagonalizes the complete
reciprocal crossing spectrum in exact-integral polynomial spaces. This treats
the crossing matrix as potentially indefinite and covers the full finite-basis
spectrum, rather than only three sampled natural-frequency branches.
Negative dynamic-stiffness inertia does not imply structural instability.

The [first numerical audit](../../../../successors/blade-critical-speeds-v1/results/independent.json)
has maximum scaled FE64/polynomial24 RPM difference7.694e-10 and shape-probe
difference1.052e-9. The18-to24-order RPM change is below5.296e-34. These are
numerical comparisons, not calibrated material or physical uncertainty.
Unit-mass crossing shapes have nonzero overlaps with both inherited unit
spatial profiles1 and2s. Actual harmonic force amplitudes, phases and damping
remain unknown; no response magnitude or physical resonance is inferred.

## Analytic followup after numerical capture

After observing the numerical results, a separate
[versioned proof derivation](../../../../successors/blade-count-theorem-v1/README.md)
and [exact-rational source guards](../../../../successors/blade-count-theorem-v1/results/count-proof.json)
establish the same0/1/1 count for the mathematical continuum model with the
recorded central parameters. This is a post-capture analytic result, not
preregistered empirical confirmation. The original numerical source/results
retain their finite-basis-only claim and unchanged certificate fields.

For the clamped beam space, a weighted ground-state identity gives `G>=M`
when hub radius is nonnegative, and Cauchy gives `Kb>=12M`. Therefore no1P
crossing exists. A rationally bounded second characteristic root exceeds4.6.
The recorded cap is kappa=52.554898..., and
`4.6^4-8*kappa_cap=27.306413...>0` excludes every mode2 or higher for1P/2P/3P
through the cap. A quadratic trial shape proves a first-mode crossing for2P
and3P; concavity of the first Rayleigh eigenvalue makes each crossing unique.
The derivation supplies deliberately broad root enclosures, rounded outward
to whole RPM in the table. Exact fractions and directed square-root bounds
are retained in the proof artifact.

All11 rational guard predicates pass. The
[separate readback checks](blade-critical-proof-checks.json) recompute source
scaling/margins and validate four directed square-root enclosures. Five authored
tests per runtime check arithmetic and polynomial identities; the universal
argument is the derivation, not those finite tests. No proof assistant or
external mathematical review is claimed. Exact recorded parameter renderings
are not actual-property uncertainty intervals, so physical rotor counts remain
unqualified when the model or parameters change.

## Reproduction and preservation

The [replay receipt](blade-critical-replay.json) records byte-identical primary,
independent and analytic-guard reports on existing Python3.12.14 and3.11.16.
The numerical stage's ten authored tests pass on each runtime and
[six registered forgeries](blade-critical-forgeries.json) are denied.
[Native AE-03 checks](blade-critical-native-checks.json) pass28 tests,3536 sizing
ledgers,30400 Decimal intervals, pilot/main replay, analysis, diagnostics,
export and45 FND envelopes. [New FND checks](blade-critical-fnd.json) validate
two envelopes and six integrity/schema denials on existing3.12 only; they
validate neither physics nor the mathematical derivation.

The numerical stage froze ten local files and44 upstream raw files before
its first count. The later analytic successor separately froze five files and
six upstream raw files before checking its source guards. No earlier frozen
source, outcome or claim was overwritten.
[Canonical owner verification](blade-critical-speeds-v1-verification.json)
binds both stages and their different proof boundaries.

The unloaded straight uniform Euler-Bernoulli assumptions, partial NASA
properties and source exclusions remain: no shear/rotary inertia, lag/torsion,
precone, aeroelastic forcing/damping, response amplitude, qualified strength,
fatigue, assembled rotor or safe-operation result. Storage Guard measured
17.4GiB free against34GiB required; no installation, new environment, source
export, branch, commit, push or PR was created. Recovered laptop data remains
uninspected and unmerged.
