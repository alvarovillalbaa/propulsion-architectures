# Uniform homogeneous transient energy

Version `ae03/transient-energy/1.0.0`, 2026-11-22. This separately frozen
successor extends the same fixed-spin Kelvin beam to arbitrary finite-energy
initial perturbations. The [derivation](reference.md) proves a continuum
Lyapunov estimate without requiring common stiffness/damping eigenfunctions.

All 26 source views, 17 operator-speed pairs and 12 unchanged alpha/tau
rectangles remain. The 204 operator families contain 187 uniform exponential
energy-decay certificates and 17 uniform-contraction obstructions from an
undamped member. Their projections retain all 312 view/parameter roles and
936 energy-target roles: 858 sufficient all-future horizons, 78 obstructions.
The targets are fractions 2^-1, 2^-10 and 2^-20 of initial total energy.
Three registered Lyapunov choices retain 561 witnesses and 1,683 candidate
horizon certificates. These are sufficient model times, not actual minimum
settling, physical damping measurements or relative forced-response budgets.

The [findings](../../docs/results/2026/11-22/transient-energy-findings.md),
[protocol](protocol.json) and
[owner receipt](../../docs/results/2026/11-22/transient-energy-verification.json)
record the exact scope. First capture/audit, both complete runtime replays,
32 controls per interpreter, 32 complete reconstruction refusals and ten
derived FND artifacts pass. Four exact tables retain 1,718 rows/22,573 cells.
Nine native commands preserve all old accounting, spectra and outcomes.

Use `study.py capture|replay --freeze-sha256 HASH` and
`audit.py capture|replay --freeze-sha256 HASH --study-sha256 HASH`, with
`--audit-sha256 HASH` on audit replay. Frozen code and first outcomes are
immutable. The work remains offline, standard-library only and separate
from material calibration, spinup, stress, fatigue and rotor qualification.
