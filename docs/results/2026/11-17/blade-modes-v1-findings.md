# Free flap modes with centrifugal prestress

The [new AE-03 modal successor](../../../../successors/blade-modes-v1/README.md)
adds consistent translational mass to the preserved straight-beam energy model.
It retains13 authored speeds,39 FE matrix solves and117 first-three eigenpairs,
all completed without failure. The independent global-polynomial model retains
52 solves and156 eigenpairs. Earlier static, chemistry and fatigue-source
studies remain immutable.

These are infinitesimal free modes about an unloaded straight centrifugal
state. The predecessor's50N transverse loads are omitted explicitly. Geometry,
288.15K density/modulus, interpolation and isotropic assumptions retain their
partial NASA source ancestry. The source supplies no qualified strength or
measured modal data. Mode normalization is arbitrary; it is no operating
displacement, stress amplitude or fatigue history.

Finest64-element frequencies, rounded for presentation:

| Speed RPM | First flap mode Hz | Second mode Hz | Third mode Hz |
|---|---:|---:|---:|
| 0 | 24.250 | 151.973 | 425.529 |
| 1500 | 37.855 | 166.568 | 440.391 |
| 3000 | 62.372 | 204.108 | 481.937 |

All three frequencies increase with squared speed in this model. Both nested
FE refinement and nested polynomial refinement lower the Ritz eigenvalues,
as expected from the variational model. The maximum FE64 versus polynomial24
scaled frequency gap is1.5742e-7; the corresponding shape-probe gap is3.1914e-7.
These are approximation comparisons, not rigorous continuum-error bounds or
physical uncertainty. The zero-spin analytic cantilever benchmark also passes.

The rising modal frequency still crosses rising authored kinematic lines:

| Mode | Reference harmonic | Adjacent speed interval RPM | Interpretation |
|---|---|---|---|
| First flap mode | 2P | 750–1000 | Sign change in both finest finite-basis models |
| First flap mode | 3P | 500–750 | Sign change in both finest finite-basis models |

Here `kP=k*rpm/60Hz`. No excitation strength, phase or damping is known. These
are retained adjacent-grid sign changes, not an exhaustive continuous-speed
root search, an exact crossing RPM or physical resonance qualification.
The intervals motivate forced-response investigation; higher free frequency
alone does not establish an operating margin.

The [independent first audit](../../../../successors/blade-modes-v1/results/independent.json)
passes2395 checks. It uses exact-rational polynomial integrals, mass Cholesky
whitening and Jacobi spectra, with no FE solver import. Separate element
polynomial reconstruction checks reported shapes, consistent mass, bending and
geometric forms, weak eigen residuals and mass orthogonality. The18-to24-order
scaled frequency/shape changes are at most9.028e-23 and7.136e-13 respectively.
Both methods share the continuum assumptions and source parameters.

The [primary first report](../../../../successors/blade-modes-v1/results/study.json)
and audit replay byte-for-byte on existing Python3.12.14 and3.11.16; see the
[replay receipt](blade-modal-replay.json). Eleven distinct authored tests pass
on each runtime. [Six registered forgeries](blade-modal-forgeries.json) are
denied, including erased geometric energy, altered frequency/shape, missing
mesh and changed harmonic intervals. The [new FND receipt](blade-modal-fnd.json)
records one envelope and three integrity/schema denials on existing3.12 only;
FND validates no physics. The [native receipt](blade-modal-native-checks.json)
retains28 tests,3536 sizing ledgers,30400 independent intervals and native
replay/analysis/diagnostics/export/45-envelope checks.

The [39-row frequency CSV](blade-modal-frequencies.csv) exports all finest FE
and polynomial frequencies, discretization gaps and1P/2P/3P detunings. Its
digits are computational output, not material precision. The
[canonical owner verification](blade-modes-v1-verification.json) binds source,
first outcomes and checks. Eleven local scientific files and29 upstream raw
files were sealed before the first modal sweep. No postfreeze source or first
outcome was replaced.

Shear and section rotary inertia, torsion/lag, precone, Coriolis coupling,
aerodynamic forces, damping, forced response, material uncertainty, fatigue
allowables and assembled-rotor behavior remain unresolved. The parent's
slenderness/centrifugal-axial-strain criteria are authored approximation checks,
not strength or safe-operation limits. No hardware, flight, installation,
fresh environment, source export, commit, branch, push or PR was performed.
Storage Guard measured19.0GiB free against34GiB required; only small standard-
library artifacts and existing read-only validation dependencies were used.
