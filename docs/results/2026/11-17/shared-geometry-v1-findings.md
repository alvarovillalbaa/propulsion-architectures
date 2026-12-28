# Shared geometry changes the conditional material-information result

The [shared-geometry successor](../../../../successors/shared-geometry-v1/README.md)
adds joint span,thickness,chord and hub-radius errors to the inherited two
rotating crossing frequencies and separate stationary torsion observable.
The earlier [torsion-factor scenarios](torsion-observation-v1-findings.md)
held parent flap geometry fixed. They remain valid for that stated boundary;
they do not represent dimensional metrology of the same blade.

The main distinction is between **one common length scale** and **shape errors**.
Uniform scaling changes all three frequencies by the same inverse factor and
shifts E/rho and G/rho together. It cancels from their ratio,and therefore from
the local isotropic nu conversion. Independent dimensional errors generally do
not cancel. Neither profile is supported by measured metrology here.

## Shared forward sensitivity

The [derivation and source scope](../../../../successors/shared-geometry-v1/reference.md)
differentiate both the elastic numerator and spin/mass denominator of the
inherited symmetric crossing pencil. The section-rotation contribution retains
the h^2+1 multiplier from rotary inertia and negative section-spin potential.
No baseline eigenvector is newly solved or relabeled as an observation.

At central authored nu=1/3,the FE128 log-geometry derivatives are:

| Observable | log span | log thickness | log chord | log hub radius |
| --- | ---: | ---: | ---: | ---: |
| 2P crossing | -2.032417615 | 0.999596306 | 0 | 0.032821309 |
| 3P crossing | -2.011076511 | 0.999672526 | 0 | 0.011403986 |
| Stationary torsion | -1 | 0.925791231 | -0.925791231 | 0 |

Each row sums exactly to−1 in the serialized numerical Jacobian. Uniform chord
cancels from this flap model;the stationary torsion frequency depends on the
section aspect ratio. These are reduced-model statements,not universal blade
sensitivities. The [38-row table](shared-geometry-sensitivities.csv) retains18
FE readbacks,18 independent polynomial readbacks and two torsion truncations.

The primary rectangular tanh-series derivative changes by1.57e−12 between128
and256 terms. A separate positive Prandtl double-series derivative encloses it;
the order128 enclosure is approximately[0.9257909131,0.9257924825]. Directed
partial sums and positive-tail bounds support this section-model enclosure.
No continuum enclosure is claimed for the finite-beam geometry sensitivities.

Across the registered FE64/128 versus polynomial24 comparisons,the largest
absolute geometry-derivative gap is1.08e−10. Thirty-two fresh shifted-geometry
polynomial12 spectra cover four dimensions,two harmonics,two steps and both
signs at central nu. Richardson derivatives agree within1.50e−16. These are
numerical derivative controls of an exposed model,not independent material data.

## Correlated geometry and local inverse boxes

For material groups `(ln(E/rho),ln(G/rho),ln(kappa_s))`,the inverse propagates
the same dimensional perturbation through all applicable observables before
inverting. The central FE128 example uses an authored1e−6 bound on each logged
frequency and0.001 geometry-coordinate bounds:

| Geometry profile | Local nu radius | Radius in log shear correction |
| --- | ---: | ---: |
| Exact geometry | 0.000038574 | 0.104717 |
| Common scale | 0.000038574 | 0.104717 |
| Independent dimensions | 0.005372694 | 2.351224 |
| Common scale plus shape | 0.003031181 | 1.231813 |

The common-scale profile sets all four dimensional log errors equal. Its
contribution to the nu radius is exactly zero,while the E/rho and G/rho log
radii each increase by0.002. This cancellation does not establish that a real
measurement system has only one common scale error.

Independent dimensions bounds each of logL,logt,logc,logr0 separately. Common
scale plus shape instead bounds logL and the three ratios t/L,c/L,r0/L. Thus
the admissible sets differ;the latter can allow absolute errors up to0.002 in
some dimensions. The smaller nu radius is a property of that specified error
structure,not a better instrument or an equal-budget empirical comparison.

The shear-correction radii above one expose weak information and make a
nonlinear extrapolation of these local boxes unjustified. Even the displayed
nu radii are local linearized quantities,not confidence intervals or guaranteed
nonlinear errors. No distribution,measured tolerance or calibrated model
discrepancy has been introduced. The [72-row table](shared-geometry-error-boxes.csv)
retains every profile and reading budget across three authored nu values and
both fine parent spaces.

With all four dimensions free,the full three-by-eight Jacobian has rank3 and
nullity5. The saved five independent null vectors include common material
scale and four material changes that hide geometry changes. Uniform geometry
and material scaling is an exact special combination. Additional geometry and
material evidence is still necessary;three frequencies alone do not identify
E,G,density,shear correction or nu.

## Verification and remaining boundary

The [first independent audit](../../../../successors/shared-geometry-v1/results/independent.json)
passes1,958 checks. It uses exact rational polynomial integrals,Prandtl
derivative bounds,Gauss-Jordan inversion and complete vertex enumeration.
The primary stores576 extremizing witnesses rather than duplicating every
vertex. A separate [raw exact readback](shared-geometry-exact-boxes.json)
passes20,594 predicates over all5,040 vertices and72 boxes.

[Six scientific forgeries](shared-geometry-forgeries.json) are denied.
[Four byte-exact replays](shared-geometry-replay.json) on existing Python3.12
and3.11 preserve all15 frozen stage files. Ten distinct-fixture development
tests pass on each runtime. [Native checks](shared-geometry-native-checks.json)
retain28 unit tests,3,536 ledgers,pilot/main replay,analysis,diagnostics,export
and45 legacy FND envelopes. [One new FND envelope](shared-geometry-fnd.json)
passes integrity and three tamper checks;it does not validate mechanics.
The [owner receipt](shared-geometry-verification.json) binds these artifacts.

No parent scientific source,protocol or first outcome changes. Stationary
torsion remains separate from coupled rotor dynamics. Measured section and
dimension identity,clamp/warping/model discrepancy,nonlinear inverse analysis,
strength and fatigue remain unresolved. Storage Guard allows no new environment,
source export or fresh installation. No hardware or operating authority follows.
