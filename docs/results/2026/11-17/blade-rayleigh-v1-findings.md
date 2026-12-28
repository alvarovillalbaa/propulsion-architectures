# Sectional rotary inertia: full Rayleigh and mass-only ablation

The [Rayleigh successor](../../../../successors/blade-rayleigh-v1.0.1/README.md)
adds sectional rotary mass and its associated negative spin-stiffness term to
the preserved unloaded flap model. With the same recorded geometry and partial
material card, it shifts the2P/3P crossing estimates slightly and changes matched
near-crossing complex responses by up to approximately1.04%. The previous
linear-regime classifications persist. This is a paired model sensitivity,
not physical calibration or evidence that the remaining omissions are negligible.

## First failure and refinement

The [original v1 audit](../../../../successors/blade-rayleigh-v1/results/independent.json)
has **FAIL** status: four16-element crossing comparisons exceed the registered
1e-7 relative RPM tolerance, with maximum1.966e-7. Its response,energy and
power gates pass. Source,first primary bytes,first audit and all failed gates
remain intact.

The separately frozen [deviation](../../../../successors/blade-rayleigh-v1.0.1/deviation.json)
keeps the1e-7 tolerance and refines crossing meshes from16/32/64 to32/64/128.
The original16/32/64 forced-response meshes and their tolerances stay because
those gates passed. The successor first audit passes3,087 checks; its largest
root-RPM gap is1.231e-8. The32/64 crossing conditions and all forced conditions
were already exposed; they are refinement/replay evidence,not new independent
confirmation. Both first-outcome lineages replay exactly on Python3.12/3.11.

## Physical change and matched comparison

For S=integral u_s v_s and tau=I/(A L²)=1/67500, the full model uses
`M_total=M+tau*S` and `K=Kb+kappa*(G-tau*S)`.
A rotating-section velocity derivation gives both added terms; adding mass
alone omits a coordinate-dependent spin kinetic term. The accessible
[primary article](https://journals.sagepub.com/doi/10.1177/09576509221089146)
supports this structure in its equations3,24,25. The
[local derivation](../../../../successors/blade-rayleigh-v1/reference.md)
states source-reading limits and derives the geometry-specific equations.
No published NREL results or parameters are transferred to this blade.

The mass-only variant is an intentionally incomplete energy ablation. All
models use identical speeds,forcing shapes and the parent numerical damping
coefficient alpha; damping is proportional to each model's complete mass.
Alpha is not recalibrated to the changed zero-spin frequency.

| Crossing | Parent EB,FE64 RPM | Full Rayleigh,FE64 RPM | Mass-only,FE64 RPM | Full change, RPM |
|---|---:|---:|---:|---:|
| 2P | 895.779162 | 895.722029 | 895.733455 | -0.057134 |
| 3P | 526.598618 | 526.575052 | 526.577409 | -0.023566 |

Every declared finite basis counts zero1P,one2P and one3P crossing through
3000RPM for both variants. The earlier EB continuum-count theorem remains
unchanged and does **not** transfer to the Rayleigh operator. The
[six-row crossing CSV](blade-rayleigh-crossings.csv) retains matched FE64
comparisons and independent polynomial24 values.

Full Rayleigh repeats all60 exposed parent load/damping conditions. The
mass-only ablation repeats the12 center conditions. Each has three FE meshes
and three independent polynomial orders:216 new FE forced solves and216
independent forced solves per captured lineage. The1N/50N alternatives derive
by linear scaling,not independent measurements. Full Rayleigh retains58/60
one-newton conditions within the authored approximation regime and2 outside;
all60 derived50N alternatives exceed it. The mass-only center subset retains
10/12 one-newton conditions within and2 outside;all12 at50N exceed it.

The largest full-model matched complex-probe change relative to EB is1.0383%;
the largest absolute relative tip-amplitude change is0.4682%. These measure
different response features and denominators. Neither is a calibrated model-error
bound. The [144-row response CSV](blade-rayleigh-response.csv) keeps each
variant,force alternative,complex tip,change and regime.

## Verification boundary

The independent route uses exact-rational polynomial matrices,real block
Gaussian elimination and a complete bending-whitened crossing spectrum.
The primary uses Hermite FE matrices,complex banded LDL and inertia counts.
Reconstructed cubic integrals reread bending,tension,rotary mass,spin potential,
power and dynamic weak residuals. The maximum FE64/polynomial24 probe gap is
1.253e-7;FE32/FE64 probe change is1.878e-6. These are numerical comparisons.

The [exact bound readback](blade-rayleigh-exact-bounds.json) passes1,728 rational
predicates on144 saved FE/Ritz fields,including both force alternatives. It
also verifies a positive exact full-model stiffness lower multiplier from
S<=Kb/2 over the recorded0..3000RPM range. This establishes model coercivity
there;it does not prove continuum crossing counts or response errors.

[Six registered forgeries](blade-rayleigh-forgeries.json) are denied.
[Replay evidence](blade-rayleigh-replay.json) preserves the failed and passing
lineages by hash,bytes and string-valued nanosecond mtimes. Twelve development
fixtures pass on each runtime for both local versions. The
[native checks](blade-rayleigh-native-checks.json) retain28 legacy unit tests,
verification,pilot/main replay,analysis,diagnostics,export and legacy FND checks.
The [new FND check](blade-rayleigh-fnd.json) passes one envelope and three tamper
denials on existing3.12 only;it validates interchange integrity,not physics.
The [canonical receipt](blade-rayleigh-verification.json) binds the evidence.

## Remaining scope

The model remains infinitesimal and shear-free. Warping,torsion,lag,precone,
axial-extension dynamics,aerodynamic feedback,transients,nonlinear saturation,
material uncertainty and qualified fatigue/strength remain absent. Source-bound
nominal strain criteria are approximation checks,not operating allowables.
No real force spectrum or damping was identified. Formal out-of-regime fields
are retained without claiming physical nonlinear amplitudes.

Storage Guard reports16.1GiB free versus34GiB required. Existing runtimes were
reused;no installation,source export or fresh-install acceptance was created.
There are no new commits,branches,pushes or PRs. Recovered laptop data has not
been inspected or merged. The next structural question is how shear flexibility
compares with this correction under explicit shear-property assumptions;physical
inference separately requires independently sourced material/load/damping data.
