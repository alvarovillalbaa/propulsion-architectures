# Shear flexibility with independent displacement and section rotation

The [new successor](../../../../successors/blade-shear-v1/README.md) adds shear
flexibility to the preserved rotating Rayleigh model. With an authored central
Poisson ratio1/3 and shear factor5/6,the paired FE64 crossing estimates shift
by about-0.124RPM at2P and-0.063RPM at3P. Matched complex displacement changes
reach2.2472%;the largest absolute relative tip-amplitude change is1.0162%.
The recorded approximation-regime classifications persist. These are paired
model sensitivities,not material calibration or evidence that all remaining
rotor effects are small.

## New fields and assumptions

Displacement u=w/L and section rotation psi are independent. The root fixes
u and psi,while displacement slope remains free. Mean shear is u_s-psi;
normal bending strain uses psi_s rather than u_ss. The model includes shear
energy,sectional rotary mass and the negative spin-stiffness term consistently.
Source E,rho,geometry,temperature,centrifugal resultant and numerical alpha
remain unchanged. There is no transverse mean load or applied section moment.

The partial NASA card supplies no measured Poisson ratio or shear modulus.
Nu0.25/1/3/0.4 and kappa_s=5/6 are therefore explicit authored sensitivities,
using G=E/[2(1+nu)]. Their spread is not an uncertainty/confidence interval.
The [derivation](../../../../successors/blade-shear-v1/reference.md) records
the accessible primary-article scope and unsuccessful TU Delft full-text reads.
No wind-turbine numerical results or material qualification are transferred.

Primary fields are C1 cubic Hermite displacement and C0 quadratic rotation
with independent midpoint rotations. The derivative of each displacement
field belongs to the rotation space,so the zero-shear constraint retains all
2n clamped Rayleigh bending degrees of freedom. Full polynomial integration
retains the shear energy. Distinct static fixtures check uniform/triangular
tip deflection,nonzero root displacement slope and the high-shear-stiffness
limit. No universal error or inf-sup theorem is claimed.

## Captured matrix and results

There are27 FE crossing cases on32/64/128 elements and27 complete independent
spectra at global polynomial orders12/18/24,covering1P/2P/3P through3000RPM
for all three authored Poisson ratios. Every finite basis finds zero1P,one2P
and one3P crossing. Prior EB continuum-count theorems do not transfer.

| Authored nu | 2P FE64 RPM | 3P FE64 RPM |
|---|---:|---:|
| 0.25 | 895.606045 | 526.516298 |
| 1/3 | 895.598315 | 526.512382 |
| 0.4 | 895.592131 | 526.509249 |
| Parent Rayleigh | 895.722029 | 526.575052 |

The [nine-row crossing CSV](blade-shear-crossings.csv) retains counts,paired
FE64 differences and independent polynomial24 estimates. The small authored
nu spread must not be interpreted as measured material variability.

The central ratio repeats all60 exposed parent forcing/speed/damping cases.
The other ratios repeat12 center cases each. These84 unit-force conditions give
252 FE and252 independent polynomial forced solves. All reused conditions are
paired model comparisons,not independent physical observations. The1N/50N
alternatives derive by linear scaling,with no nonlinear amplitude prediction.

Both bases retain58/60 central one-newton conditions within the authored
approximation regime and2 outside. Each noncentral12-case subset retains10
within and2 outside. All84 derived50N alternatives exceed at least one limit.
No condition has an indeterminate classification. The
[168-row response CSV](blade-shear-response.csv) keeps force alternatives,
formal complex tips,response changes,mean shear,rotation and normal-strain bounds.

Five criteria now cover displacement/span,slope,section rotation,mean shear
and DC-plus-bending nominal normal strain. The added rotation/shear thresholds
0.1/0.005 are authored approximation limits. Mean shear is not resolved peak
cross-section shear stress,and none of these criteria is a strength allowable.
Formal out-of-regime solutions remain visible without physical-amplitude claims.

## Verification

The first independent audit passes3,955 checks with no retained solver failures.
It uses independent global s*Legendre fields,exact rational forms,dense real-block
elimination and complete elastic-metric spectral whitening. FE cubic/quadratic
fields are separately reintegrated for all five forms,weak residuals,energies
and powers. Largest scaled comparisons are:

| Comparison | Maximum |
|---|---:|
| FE/reference root RPM | 1.230e-8 |
| FE64/polynomial24 displacement or rotation probes | 1.252e-7 |
| FE32/FE64 displacement or rotation probes | 1.876e-6 |
| Polynomial18/24 rotation probes | 8.357e-18 |
| Reconstructed FE weak residual | 4.634e-42 |

These are numerical comparisons,not continuum-response error or physical
uncertainty certificates. The [exact bound checker](check_blade_shear_bounds.py)
passes3,360 rational inequalities over168 saved FE/Ritz two-field expansions.
It also checks a positive exact stiffness lower multiplier from
integral psi²<=integral psi_s²/2 over the recorded speed range. This establishes
coercivity of the stated model,not a crossing-count or response-error theorem.

[Registered forgeries](blade-shear-forgeries.json) test root location,shear
energy,rotation probes,normal-strain bounds,coverage and false measured-property
claims. [Replay evidence](blade-shear-replay.json) records exact first primary
and independent bytes on existing Python3.12/3.11,with unchanged source/output
hashes,bytes and string-valued nanosecond mtimes. Eleven development fixtures
pass on both runtimes. A constant-field derivative error found during development
was corrected before sealing and retained in development provenance.

The [native checks](blade-shear-native-checks.json) pass28 legacy unit tests,
verification,pilot/main replay,analysis,diagnostics,export and legacy FND checks.
The [FND check](blade-shear-fnd.json) concerns envelope/raw payload integrity
on existing3.12 only;it does not validate physics or calibration. The
[canonical receipt](blade-shear-verification.json) binds the exact local evidence.

## Remaining scope

The model remains uniform,infinitesimal and uncoupled in flap. Warping,lag,
torsion,precone,axial-extension dynamics,aerodynamic feedback,transients and
nonlinear saturation remain absent. Real shear properties,force spectra,damping,
material uncertainty,strength and fatigue qualification are unresolved. Earlier
signed-history/AE05 exchanges remain unprestressed and were not silently replaced.

Storage Guard reports15.9GiB free versus34GiB required. No installation,new
environment,source export or fresh-install acceptance is created. All earlier
scientific sources and first outcomes remain,including the failed Rayleigh v1.
There are no new commits,branches,pushes or PRs,and no recovered laptop data
has been inspected or merged. Further structural work can test coupled rotor
effects or parameter identifiability;physical inference needs independent data.
