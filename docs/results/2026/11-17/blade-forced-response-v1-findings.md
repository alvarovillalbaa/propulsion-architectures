# Authored forced flap response near2P/3P

The [frozen successor](../../../../successors/blade-forced-response-v1/README.md)
computes steady harmonic response using the prior unloaded beam, partial material
card and numerical crossing locations. Both discretizations retain the same
negative finding: every50N alternative exceeds the authored linear-regime
criteria. At1N,58 of60 conditions meet those criteria and two exceed them.
These are formal model results under hypothetical forcing and damping, not
measurements, qualified strength or operating limits.

## Question and comparison

The registered matrix has two harmonics, speed ratios0.95/0.99/1/1.01/1.05
around the inherited FE64 crossing estimates, three zero-spin reference damping
ratios0.005/0.02/0.05, and uniform/outward-triangular loads. All bases use the
same physical speeds and mass-proportional damping coefficient. The base has
no transverse mean load. The1N and50N amplitudes are authored sensitivities;
50N derives by linear scaling and is not an independent solver or specimen.

The60 unit-force conditions produced180 FE solves on16/32/64 elements and180
independent polynomial solves at orders12/18/24. All conditions and first
outputs remain. No numerical undamped-pole solve is attempted: the inherited
root is an estimate, and each finite basis has a slightly different exact pole.
The formal zero-damping compatibility limit is derived in the
[reference](../../../../successors/blade-forced-response-v1/reference.md).

## Response and regime findings

At the common center speed, formal1N tip amplitudes are:

| Harmonic | Reference damping ratio | Uniform, mm | Triangular, mm |
|---|---:|---:|---:|
| 2P,895.779RPM | 0.005 | 18.779 | 27.202 |
| 2P,895.779RPM | 0.02 | 4.695 | 6.801 |
| 2P,895.779RPM | 0.05 | 1.878 | 2.720 |
| 3P,526.599RPM | 0.005 | 21.321 | 30.944 |
| 3P,526.599RPM | 0.02 | 5.330 | 7.736 |
| 3P,526.599RPM | 0.05 | 2.132 | 3.094 |

The two triangular0.005 center responses exceed the deflection/span limit0.05:
their sampled lower bounds are0.060449 and0.068765. They are retained as formal
out-of-regime results, with no claim that a real blade reaches those amplitudes.
All60 alternatives at50N exceed at least one authored criterion. Neither basis
has an indeterminate classification in this matrix. Agreement does not make
the invented load/damping values physically identified.

The [120-row CSV](blade-forced-response.csv) contains each force alternative,
complex tip components, formal amplitude, bound summaries, powers and regime.
Energy/power scale by force squared;50N powers are derived, not fresh solves.
The positive-damping input and dissipated powers agree to the registered gate.
Conservation alone does not establish physical model accuracy or linear validity.

## Verification and preserved evidence

The first independent audit passes2,583 checks. Largest scaled FE64/polynomial24
probe gap is1.253e-7, FE32/FE64 probe change1.878e-6, and polynomial18/24
probe change7.396e-20. Largest reconstructed FE weak residual is9.017e-42.
These are numerical comparisons, not certified continuum-response errors.

The frozen bound routine quantizes polynomial coefficients before forming its
exact-rational controls. A separately authored
[postcapture readback](blade-forced-exact-field-bounds.json) passes1,440 exact
rational inequalities on the polynomial expansions of the saved FE vectors and
Ritz coefficients themselves, including exact source geometry and centrifugal
DC strain. It establishes enclosure for these120 recorded fields despite that
rounding boundary; it is not a universal theorem for other inputs or a change
to the first captured result. Its [checker](check_blade_forced_bounds.py)
is preserved separately from frozen study source.

Both primary and independent bytes replay exactly on existing Python3.12/3.11;
[replay evidence](blade-forced-replay.json) verifies stage hashes, sizes and
string-valued nanosecond mtimes. All six
[registered forgeries](blade-forced-forgeries.json) are denied. The
[native checks](blade-forced-native-checks.json) pass28 owner tests, verification,
pilot/main replay, analysis, diagnostics, export checks and legacy FND checks.
Eleven new development fixtures pass on both runtimes. The
[FND envelope check](blade-forced-fnd.json) passes one envelope and three
tamper denials on existing3.12; it checks interchange integrity, not physics.
The [canonical receipt](blade-forced-response-v1-verification.json) binds raw bytes.

## Limits and next question

No measured force spectrum, damping, material uncertainty, qualified allowable,
fatigue or assembled-rotor evidence was added. Constant-speed steady phasors
do not model transient buildup, spin sweeps or nonlinear saturation. Torsion,
lag, precone, shear/rotary inertia and aerodynamic feedback remain absent.
The parent static/modal/count studies and first outcomes are preserved.
Earlier AE05 stress-history exchanges remain unprestressed and have not been
silently replaced by these harmonic fields.

Storage Guard reports16.1GiB free versus34GiB required. No installation,
environment, source export or fresh-install acceptance was created. Work remains
local with no commits, branches, pushes or PRs. A useful next numerical question
is which neglected structural effects materially change these response/regime
conclusions; physical inference still needs independently sourced load/damping
and material evidence.
