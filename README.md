# propulsion-architectures

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

Use the [source register](SOURCES.md) for new work. Run `python3 -B successors/source-layout-v2/study.py replay` to check the [version 2 study](successors/source-layout-v2/README.md). Before running historical commands below, [stage the published layout](docs/runbooks/frozen-replay.md). Commands that need Git use the pinned revision in the guide.

## Field studies

- [AE-03-E · Battery range versus drive mass](studies/AE-03-E/README.md)
- [AE-03-H2 · Is hydrogen limited by installation volume?](studies/AE-03-H2/README.md)

Last updated: 2026-12-03

Sharing the first two Hunter bending modes across all pitches requires
95.669917 Hz² of additional squared-frequency allowance at printed
speeds and 93.591633 Hz² with independent half-rpm display windows.
Imposing the calculated first stationary frequency raises the
printed-speed lower bound to 119.6347 Hz².
[Findings](docs/results/2026/12-03/hunter-joint-angle-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-joint-angle-verification.json)

A rotation-only correction within ±10% leaves thrust and power gaps
in all three paired UIUC advancing sweeps. Even with independent
advance-ratio display shifts, the coefficient widths must increase
by at least 13.766, 21.322 and 21.708 times, respectively.
[Findings](docs/results/2026/12-03/uiuc-rotation-compatibility-findings.md) ·
[Verification](docs/results/2026/12-03/uiuc-rotation-compatibility-verification.json)

Across the registered additive correction box, Hunter's three
shared-pitch curves need a minimum speed-to-frequency scale ratio of
about 1.02807 with half-rpm display allowances and 1.03680 at the
printed speeds. The fractional-speed correction preserves the first
failed audit.
[Findings](docs/results/2026/12-03/hunter-relative-gain-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-relative-gain-verification.json)

With the Hunter display windows, the independent-pitch fit needs
a common +9.018821 Hz frequency correction or −378.467392 rpm
speed correction when only one axis is adjusted. The shared-pitch
shape is excluded throughout ±100 rpm and ±15 Hz of common offsets.
[Findings](docs/results/2026/12-03/hunter-common-zero-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-common-zero-verification.json)

The 0° and 40° Hunter series admit all five 20° frequencies
one at a time. A single shared shape requires 14.236523 Hz²
of extra allowance at 20° even when speed varies by ±0.5 rpm.
The other two holdouts have incompatible training sets.
[Findings](docs/results/2026/12-03/hunter-held-out-pitch-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-held-out-pitch-verification.json)

With shared-pitch shape constraints and independent ±0.5 rpm
speed allowances, the exact Hunter first-mode threshold
rounds to 14.236523 Hz² of additional squared-frequency allowance.
The three active readings all come from the 20° series.
[Findings](docs/results/2026/12-03/hunter-shared-pitch-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-shared-pitch-verification.json)

One frequency change can reconcile the Hunter joint-mode fit
at 0° and 20° pitch. Five readings qualify at 0° and three
at 20°. The smallest changes at printed speeds are 145.767
and 148.873 mHz beyond the display interval, respectively.
[Findings](docs/results/2026/12-03/hunter-single-reading-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-single-reading-verification.json)

At 0° pitch, the joint Hunter discrepancy is enclosed by
0.028356–0.033033% with independent ±0.5 rpm and ±0.005 Hz
allowances. At 20°, the first mode still sets the threshold.
[Study](successors/hunter-joint-speed-window-v1/README.md) ·
[Findings](docs/results/2026/12-03/hunter-joint-speed-window-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-joint-speed-window-verification.json)

At 0° pitch the two Hunter bending modes jointly require a
0.044940% relative frequency discrepancy at the printed speeds
with ±0.005 Hz allowance. The first mode alone fits the concavity
constraint. Both modes meet the joint shape constraints at 40°.
[Study](successors/hunter-joint-mode-curvature-v1/README.md) ·
[Findings](docs/results/2026/12-03/hunter-joint-mode-curvature-findings.md) ·
[Verification](docs/results/2026/12-03/hunter-joint-mode-curvature-verification.json)

At 20° pitch, the Hunter first-mode measurements require about
0.062487% minimum relative frequency discrepancy for a concave curve of
squared frequency against squared speed, even with ±0.005 Hz and
±0.5 rpm display allowances. With the same frequency allowance, a
speed halfwidth of ±4.807047 rpm permits a concave fit.
[Findings](docs/results/2026/12-02/hunter-first-mode-curvature-findings.md) ·
[Verification](docs/results/2026/12-02/hunter-first-mode-curvature-verification.json)

Against 23 archived vacuum-test frequencies, the rotating-frame
term reduces first-mode mean relative error from 18.93% to 2.69%.
Any nondecreasing first-mode curve that ignores pitch needs at
least 12.5733% worst-point relative error on the reported data.
[Findings](docs/results/2026/12-02/hunter-twisted-blade-findings.md) ·
[Spectrum verification](docs/results/2026/12-02/hunter-twisted-blade-verification.json) ·
[Order verification](docs/results/2026/12-02/hunter-pitch-order-verification.json)

Across 2,900–3,000 rpm, the five fixed rotating triples retain
first-flap reversal with ±1 mHz additive error and at most
1 rpm pair separation. At exactly matched speeds the common
reading halfwidth is 9.5512–9.6035 mHz.
[Findings](docs/results/2026/12-02/blade-speed-correlation-findings.md) ·
[Verification](docs/results/2026/12-02/blade-speed-correlation-verification.json)

At the five inherited rotating settings, a 1 rpm mismatch
still permits full first-flap reversal with ±1.4 mHz additive
error per reading. At 10 rpm none of those settings admits
strict reversal even at zero additive error. The inherited
rest setting still tolerates at least 9.7369 mHz.
[Study](successors/blade-reading-budget-v1/README.md) ·
[Findings](docs/results/2026/12-02/blade-reading-budget-findings.md) ·
[Verification](docs/results/2026/12-02/blade-reading-budget-verification.json)

Independent speed mismatch excludes the five inherited first-flap
reversal settings at 3,000 rpm by a one-sided width of 0.013 rpm.
At the inherited rest setting, a fixed reversal remains
attainable through 6.264 rpm and is excluded at 6.269 rpm.
[Study](successors/blade-speed-mismatch-v1/README.md) ·
[Findings](docs/results/2026/12-02/blade-speed-mismatch-findings.md) ·
[Verification](docs/results/2026/12-02/blade-speed-mismatch-verification.json)

With ±0.01 Hz additive reading error, a shared ±50 ppm
calibration gain leaves the three first-flap reversal brackets
at their prior values. Independent gains raise the required
root scatter by at least 2,564, 7,639 and 7,876 ppm.
[Study](successors/blade-clock-calibration-v1/README.md) ·
[Findings](docs/results/2026/12-02/blade-clock-calibration-findings.md) ·
[Verification](docs/results/2026/12-02/blade-clock-calibration-verification.json)

With ±0.01 Hz error per reading, the minimum joint-scatter
allowances for a resolvable first-flap reversal lie in 25,805–26,001,
76,498–76,694 and 71,042–71,238 ppm in the three modeled cases.
All three earlier strict reversal witnesses are below the
frequency separation required by that reading-error bound.
[Study](successors/blade-resolved-reversal-v1/README.md) ·
[Findings](docs/results/2026/12-02/blade-resolved-reversal-findings.md) ·
[Verification](docs/results/2026/12-02/blade-resolved-reversal-verification.json)

Across 0–3,000 rpm and common bending scales 0.9–1.1,
the joint-scatter thresholds for a full first-flap reversal
lie in 14,257–14,367, 50,090–50,169 and 44,627–44,719 ppm
for the three inherited cases. All upper witnesses use
3,000 rpm and a common bending scale of 1.10.
[Study](successors/blade-domain-reversal-v1/README.md) ·
[Findings](docs/results/2026/12-02/blade-domain-reversal-findings.md) ·
[Verification](docs/results/2026/12-02/blade-domain-reversal-verification.json)

The outboard-force and complementary profiles retain their first-flap
order across 0–3,000 rpm and common rigidity 0.9–1.1 at the three
inherited joint allowances. Each adjacent swap is individually
attainable at 3,000 rpm. A full reversal requires more joint scatter,
with three certified threshold brackets at the inherited common scales.
[Findings](docs/results/2026/12-02/blade-three-way-order-findings.md) ·
[Verification](docs/results/2026/12-02/blade-three-way-order-verification.json)

The three rotating reversal cases each have one first-flap crossing
per adjacent profile comparison over 0–3,000 rpm. All six crossing
intervals are narrower than 0.013 rpm at the fixed parameter corners.
[Findings](docs/results/2026/11-28/blade-order-crossings-findings.md) ·
[Verification](docs/results/2026/11-28/blade-order-crossings-verification.json)

With ±0.2% independent bending-rigidity variation, the certified joint
allowance for first-flap order runs from ±1 ppm at 28 N·m/rad to
±10,854 ppm at 7,168 N·m/rad. Three matched controls at other material
allowances retain order at rest and reverse during rotation.
[Full sweep and stationary controls](docs/results/2026/11-28/blade-joint-scatter-findings.md) ·
[Direct evaluator](docs/results/2026/11-28/blade-joint-direct-method.md)

With ±10% common bending-rigidity variation, the modeled
28 N·m/rad joint preserves first-flap order through ±0.2029%
of blade-to-blade variation over 0–3,000 rpm. At ±0.2037%
the uniform and complementary profiles exhibit a strict reversal.
[Study](successors/blade-shared-rigidity-v1/README.md) ·
[Findings](docs/results/2026/11-28/blade-shared-rigidity-findings.md) ·
[Verification](docs/results/2026/11-28/blade-shared-rigidity-verification.json)

With the 28 N·m/rad root spring, independent bending-rigidity
variation through ±0.20401% preserves first flap order over
0–3,000 rpm. At ±0.20402%, uniform and complement switch
order at zero rpm. The clamped bracket begins at ±0.2805%.
[Study](successors/blade-compliant-rigidity-v1/README.md) ·
[Findings](docs/results/2026/11-27/blade-compliant-rigidity-findings.md) ·
[Verification](docs/results/2026/11-27/blade-compliant-rigidity-verification.json)

Five modeled rotational root springs preserve the three first
flap frequency orders at every common speed from 0 to 3,000 rpm.
At 1,500 rpm the 28 N·m/rad spring compresses the spread between
complementary profiles from about 0.09452 to 0.00203 Hz.
[Study](successors/blade-root-spring-v1.0.1/README.md) ·
[Findings](docs/results/2026/11-27/blade-root-spring-findings.md) ·
[Verification](docs/results/2026/11-27/blade-root-spring-verification.json)

The three profiles retain their first flap ordering for independent
pointwise rigidity deviations of ±0.2805% at every common speed
from 0 to 3,000 rpm. At ±0.2806%, the uniform profile overtakes
the complement at zero rpm under opposite rigidity corners.
[Study](successors/blade-rigidity-tolerance-v1/README.md) ·
[Findings](docs/results/2026/11-27/blade-rigidity-tolerance-findings.md) ·
[Verification](docs/results/2026/11-27/blade-rigidity-tolerance-verification.json)

The same three moment-matched blade profiles retain their first flap
frequency order at every common constant speed from 0 to 3,000 rpm.
At the 1,500 rpm fixture speed the complementary profiles differ by
0.094520–0.094522 Hz in the continuous prestressed beam.
[Study](successors/blade-balanced-spin-v1/README.md) ·
[Findings](docs/results/2026/11-27/blade-balanced-spin-findings.md) ·
[Verification](docs/results/2026/11-27/blade-balanced-spin-verification.json)

Fixed total mass, centroid and polar inertia permit a 0.1229–0.1279 Hz
spread in the first flap frequency of the stationary continuous beam
across three profiles. Their ordering persists through 73 rpm in the
centrifugally prestressed model.
[Study](successors/blade-balanced-modes-v1/README.md) ·
[Findings](docs/results/2026/11-27/blade-balanced-modes-findings.md) ·
[Verification](docs/results/2026/11-27/blade-balanced-modes-verification.json)

Blade mass and balance fix the modeled root loads. With polar inertia
also fixed, a feasible redistribution still increases the centrifugal
force at three quarters span by 8.39%. The sharp midspan bending
departure falls from 8⅓% to 1.967%.
[Study](successors/blade-balanced-mass-v1/README.md) ·
[Findings](docs/results/2026/11-27/blade-balanced-mass-findings.md) ·
[Verification](docs/results/2026/11-27/blade-balanced-mass-verification.json)

Four bending-growth cases survive all four tested smooth ramp
durations at fixed period in the three-term model. With the parent
plateaus held and 1.44 ms ramps added, those four cases decay.
[Study](successors/smooth-spin-v1/README.md) ·
[Findings](docs/results/2026/11-26/smooth-spin-findings.md) ·
[Verification](docs/results/2026/11-26/smooth-spin-verification.json)

With positive damping, alternating centrifugal stiffness gives real
bending growth in four of nine 1,500–3,000 rpm dwell pairs in the
three-term Galerkin model. All nine fixed-speed controls decay.
[Study](successors/periodic-spin-v1/README.md) ·
[Findings](docs/results/2026/11-26/periodic-spin-findings.md) ·
[Verification](docs/results/2026/11-26/periodic-spin-verification.json)

The [intermittent-viscosity successor](successors/intermittent-viscosity-v1/README.md)
guarantees fixed-spin energy decay when the required damping floor is met
for more than half of every window. The active time may be fragmented
under locally finite switching. Four illustrative fractions above half
give 2,496 sufficient times over 136 viscosity families, including 34
with material damping alone. [Findings](docs/results/2026/11-24/intermittent-viscosity-findings.md) ·
[Verification](docs/results/2026/11-24/intermittent-viscosity-verification.json)

The [intermittent mass-damping successor](successors/intermittent-mass-v1/README.md)
allows the mass-proportional damping term to switch off under a minimum
integrated rate in every 250 ms window. It certifies 468 sufficient
energy-fraction times across 51 fixed-spin families and two dose floors.
The [findings](docs/results/2026/11-24/intermittent-mass-findings.md) retain
the 78 zero-peak target obstructions and the 624 material-viscosity roles
from the parent evidence. Physical damping histories and rotor qualification
remain open.

The [variable-damping successor](successors/variable-damping-v1/README.md) now
extends homogeneous energy decay to arbitrary bounded measurable alpha(t),tau(t)
inside the old fixed-spin rectangles, without derivative or dwell-time bounds.
Its [findings](docs/results/2026/11-22/variable-damping-findings.md) retain all
204 families and 936 targets: 187 families decay, 858 targets have sufficient
all-future horizons and 78 retain an undamped-history obstruction. Both complete
runtime replays and separate reconstructions pass. Source-domain labels remain;
old steady/onset phasors do not automatically transfer to variable damping.
Physical material histories, initial energy, spinup, stress/fatigue and rotor
qualification remain open. The
[owner receipt](SOURCES.md#variable-damping-verification)
records source and outcome preservation.

The [forced-approach successor](successors/forced-approach-v1/README.md) now
connects the same energy estimate to incremental rest under every common
harmonic forcing phase. Its
[findings](docs/results/2026/11-22/forced-approach-findings.md) retain all 5,616
budgets, with 5,148 sufficient periodic-approach and 2,571 quasi-static
all-future amplitude bounds. Of the latter, 1,455 retain the declared 1D
domain; outside-domain and benchmark labels stay explicit. Both full runtime
replays and separate reconstructions pass. These are sufficient model times,
without physical calibration, optimal settling or rotor qualification.

The [transient-energy successor](successors/transient-energy-v1/README.md) now
certifies uniform decay of arbitrary finite-energy homogeneous perturbations
in 187 of 204 fixed-spin operator/parameter families. Its
[findings](docs/results/2026/11-22/transient-energy-findings.md) retain all 312
view roles and 936 energy targets: 858 sufficient all-future horizons and 78
obstructions from an undamped member. Both complete runtime replays and separate
reconstructions pass. This does not identify actual initial energy, relative
forced-response timing, physical damping or rotor qualification.

The [material-bending successor](successors/kelvin-bending-v1/README.md) now
adds C=alpha M+tau K0, damping elastic bending while keeping centrifugal
stiffness conservative. Its [findings](docs/results/2026/11-22/kelvin-bending-findings.md)
retain 1,872 parameter rows and 5,616 budget roles through noncommuting form
bounds and an infinite-mode error floor. Both complete runtime replays and
separate audits pass, with exact parity of all 1,872 old mass-only decisions.
The two positive-viscosity cards refute all their 816 formerly unavailable
budget roles, while old source-domain and spectral labels remain unchanged.
The coefficients are hypothetical; physical material damping, forcing
bandwidth and rotor/native qualification remain open. The homogeneous-energy
successor above treats initial perturbations separately from forcing-onset
normalization.

The [mass-damping successor](successors/modal-damping-v1/README.md) now bounds
steady harmonic error over whole authored damping-rate intervals in all 26 beam
views. Its [findings](docs/results/2026/11-21/modal-damping-findings.md) retain
624 query/card roles and 1,872 budget roles. The highest interval loses 19 old
uniform certificates, including ten inside the old declared 1D domain: 18 become
some-rate refutations and one becomes unresolved. Both complete runtime replays
and separate audits pass,
including all 468 exact undamped parent parities. These are hypothetical
mass-proportional damping sensitivities, without measured material damping,
initial transients, source-domain changes or rotor/native qualification.

The [shifted-window study](successors/shifted-window-v1/README.md) now covers
every observation start and all real durations above a stated lower boundary.
Its [findings](docs/results/2026/11-21/shifted-window-findings.md) guarantee all
72 resolved source-domain RMS conclusions from three mathematical forcing cycles,
while a one-cycle lower boundary leaves 24 unresolved under the broader timing
class. All 2,496 windows/7,488 budget roles and 936 timing cards remain. These are
conservative bounds for the same undamped fixed-spin model,without actual minimum
physical duration,clock/material/damping validation or native admission.

The [finite-cycle successor](successors/finite-cycle-v1/README.md) now gives
an O(1/N) squared-RMS convergence bound over whole forcing windows from onset.
Its [findings](docs/results/2026/11-21/finite-cycle-findings.md) retain936windows
and2808budget roles. All72resolved conclusions inside the old declared1Dsource
domain transfer from one cycle:8certificates/64refutations. Across the complete
cohort,114of116resolved roles need one cycle,the other two need two/eight and
remain outside the declared source domain. Ten parent gaps remain. These are
conservative model-window guarantees,without actual minimum-duration,physical
rotor,material-life or native-admission claims.

The [measurement-dependency successor](successors/measurement-dependencies-v1/README.md)
now binds the retained UIUC cohort to four primary methods/lineage sources and
checks 1,232 authored sensitivity roles. Its
[findings](docs/results/2026/11-21/measurement-dependencies-findings.md) show 530
strictly wider marginal-coefficient relaxations and preserve all 154 rows.
Derived power shares rotation/torque; density/diameter cancellation is conditional
on fixed corrected variables. Full reduction, physical uncertainty and native
map admission remain unqualified; no old coefficient is corrected again.

The [sine-onset successor](successors/sine-onset-v1/README.md) adds zero initial
incremental displacement/velocity at fixed spin. Its
[findings](docs/results/2026/11-21/sine-onset-findings.md) retain156queries and
468RMSbudget roles:14certified,102refuted,10unresolved and342unavailable.
At0.1/rev,all14nonzero spatial patterns refute1%RMSdespite meeting the old
particular-only budget. Exact zero sine frequency has undefined relative RMS.
All old results/domains remain;damping,physical spinup,stress and rotor
validation remain open.

The [source-pattern harmonic successor](successors/load-harmonic-v1/README.md)
now bounds the error for each inherited aerodynamic spatial pattern under an
authored sinusoidal drive. Its [findings](docs/results/2026/11-20/load-harmonic-findings.md)
retain156queries/468budget roles. At one/rev,12of14spinning nonzero-load roles
refute10%and two remain inconclusive;all14meet1%at0.1/rev. These are particular-
pattern bounds,distinct from the older worst-load norm. Missing/zero loads,
all source-domain exclusions and all previous outcomes remain. Physical forcing,
damping,transient,material-life and rotor validation remain open.

The [bending-dynamics successor](successors/bending-dynamics-v1/README.md) now
bounds the first flapwise frequency of the same fixed radial-beam cards and
compares harmonic particular response with static equilibrium. Its
[findings](docs/results/2026/11-20/bending-dynamics-findings.md) retain26views,
51Ritzbrackets and468energy-norm decisions,including101uniform-budget refutations
and one unresolved role. One-per-revolution excitation stays below the first
mode yet fails the10%uniform quasi-static budget in all spinning views. A
[versioned display correction](successors/bending-dynamics-v1/presentation-v1.0.1/README.md)
fixes17inward rounded upper displays without changing exact bounds or outcomes.
The published NASAcomparison remains numerical,with one printing-box discrepancy.
No physical rotor/damping/material-life or native admission follows.

The [graded rotating successor](successors/graded-rotating-v1/README.md) resolves
all 151 parent numerical width diagnostics while retaining the earlier outcome.
Its [findings](docs/results/2026/11-20/graded-rotating-findings.md) preserve all
120 final views, six cap refusals and three outside-domain source cases. Every
available endpoint now meets the 1% numerical resolution target. Separate graded
assembly and reverse elimination verify all retained adaptive levels; both reuse
explicitly pinned inherited numerical APIs. Three shape-ratio orders remain
indeterminate. This refines the same fixed-geometry static model; material
calibration and physical rotor admission remain open.

The [numerical rotating extrema](successors/rotating-extrema-v1/README.md) now
enclose the endpoint values for all 40 inherited load classes at three speeds.
Their [findings](docs/results/2026/11-20/rotating-extrema-findings.md) retain
280 refinement rows and 120 final views, including six cap/moment refusals.
Separate assembly and opposite elimination verify all 532 computed endpoints;
151 final endpoint widths remain above the authored 1% resolution target. In the
uniform uncapped model, absolute response falls while its max/min shape ratio
increases with spin. These are conditional static-operator results; physical
rotor qualification remains open and old outcomes stay unchanged.

The [spinning load-order theorem](successors/spin-load-order-v1/README.md) now
extends the convex load-shape extrema to continuous nonincreasing centrifugal
tension. Its [findings](docs/results/2026/11-20/spin-load-findings.md) also prove
pointwise slope/deflection and root bending order under increasing tension.
An ordinary-density increasing-tension counterexample limits the convexity claim.
All 40 source classes and three outside-domain cases remain; 786 reused continuum
interval comparisons agree. New spinning optimum values and physical rotor
qualification remain open; source-node signs are distinct from the written proof.

The [load-shape successor](successors/load-shape-bounds-v1/README.md) now derives
sharp tip-displacement bounds at fixed force and root moment over every
nonnegative load density. Its [findings](docs/results/2026/11-20/load-shape-findings.md)
retain all 40 case/cap slots, including two incompatibilities and three parent
outside-domain cases. Finite caps give attained central/outer-band extrema;
uncapped ordinary densities approach the relaxed limits. Separate equilibrium
and curvature integration verifies the bounds. These certify the written
unprestressed operator, with actual rotating-blade and material qualification open.

The [service-efficiency successor](successors/service-optimum-v1/README.md)
now encloses all 350 admitted whole-class suprema within the declared 1e-4
efficiency gap. Its [findings](docs/results/2026/11-20/service-optimum-findings.md)
combine complete anchored lower curves with continuous-J polynomial upper
covers, preserving permitted service equality. All lower bounds and 127 upper
bounds improve. The 110 capacity refusals and 1,268 source incompatibilities
remain; exact optima and physical performance are not established.

The [positive-service successor](successors/positive-service-v1/README.md) now
certifies exact continuous q=J*CT capacities for all 115 compatible source
classes. Its [findings](docs/results/2026/11-20/positive-service-findings.md)
retain 1,728 floor views: 350 admitted complete curves, 110 capacity refusals
and 1,268 source incompatibilities. All admitted views have strict subunit
efficiency upper caps with actual lower witnesses; global gaps remain.
The floors are authored dimensionless point-service constraints, with no
physical mission-service or equipment-efficiency qualification.

The [unit-ceiling successor](successors/unit-ceiling-v1.0.1/README.md) now proves
exact efficiency supremum 1 in the 21 former unit-upper classes, while every
individual admitted curve has a maximum strictly below 1. Its
[findings](docs/results/2026/11-19/unit-ceiling-correction-findings.md) retain all
432 queries, including 94 strict-subunit enclosures and 317 incompatibilities.
The continuous family approaches the ceiling as thrust and power vanish.
An exact-sign correction preserves the frozen first numerical refusal. These
are conditional ideal-model results without a finite-service efficiency claim
or physical propeller validation.

The [anchored-curve successor](successors/anchored-curves-v1/README.md)
now resolves the71previous numerical efficiency gaps at the declared resolution.
Its [findings](docs/results/2026/11-19/anchored-curves-findings.md) retain432source
queries:317incompatible and115with complete-function lower witnesses less than
2^-20below the accepted upper bounds. All345declared point proposals extend;
149strict lower-power obstructions remain. An exact fixed-anchor extension
criterion and separate source/gate audit support these conditional enclosures.
No exact global optimum,unit attainment or physical propeller validation follows.

The [coupled-efficiency successor](successors/coupled-efficiency-v1/README.md)
now adds globally strict-positive power to the ideal gate and retains all432
source queries. Its [findings](docs/results/2026/11-19/coupled-efficiency-findings.md)
enclose all115compatible maximum peaks:94upper bounds are below1and21retain
the universal ceiling1. Complete-curve lower witnesses and continuous upper
relaxations have a gap at most1e-4in44queries;71gaps remain unresolved. The
old minimum peak remains attainable. These are conditional curve-class bounds,
not measured efficiency or a proof of the exact whole-curve supremum.

The [continuous ideal-disk study](successors/momentum-admission-v1/README.md)
now applies an explicit power/thrust gate to the admitted curve classes. Its
[findings](docs/results/2026/11-19/momentum-admission-findings.md) retain432queries:
317incompatible and115compatible. Every compatible thrust function has an
admitted power function satisfying the ideal gate;44classes have every pair
passing. Of100violating extremal pairs,41admit a constant CP repair within the
source bounds and59do not. Complete-support cubic/Bernstein checks pass. This
necessary ideal-model condition is not physical validation or native admission.

The [peak-efficiency envelope study](successors/efficiency-envelope-v1/README.md)
now bounds entire admitted coefficient-function classes without selecting an
interpolant. Its [findings](docs/results/2026/11-19/efficiency-envelope-findings.md)
retain432queries:317incompatible,94finite peak ranges and21unbounded upper
suprema. Thirty-nine finite queries admit values above1, exposing the missing
physical coupling in these authored regularity/error classes. Complete cone
and quadratic certificates pass; no physical efficiency map or native admission
follows. All source points and earlier outcomes remain unchanged.

The [shared-coordinate study](successors/shared-coordinates-v1/README.md)
now requires CT and CP to use the same J in each row. Its
[findings](docs/results/2026/11-19/shared-coordinates-findings.md) retain a null
penalty in all 108 source queries, proved by 132 coordinate-order certificates
and simultaneous primals. Of 432 paired budget views, 317 are impossible and
115 compatible for every permitted J. One authored fixture has a positive
1/4 sharing penalty in both shape classes. Independent path/coordinate checks
and four exact phase replays pass. Shared model positions do not establish
physical apparatus calibration, material/RPM effects or native map admission.

The [coordinate-box successor](successors/coordinate-boxes-v1/README.md)
now allows J to move inside explicit printing intervals. Its
[findings](docs/results/2026/11-19/coordinate-boxes-findings.md) certify all 216
queries and 264 coordinate orders: 544 budget views are impossible for every
permitted J, 315 are compatible for every J and five depend on coordinates.
One source query has a strictly positive joint-versus-pairwise geometry gap.
Separate original-coordinate/cycle certificates and four exact phase replays
pass. Printing boxes are not instrument metrology; CT/CP may use different
positions, and physical RPM effects or joint component admission remain open.

The [common-curve compatibility study](successors/curve-compatibility-v1/README.md)
now certifies continuous allowance-versus-slope tradeoffs without selecting an
interpolant for the six exposed UIUC advancing sweeps. Its
[findings](docs/results/2026/11-19/curve-compatibility-findings.md) retain all 36
individual/pooled families, 334 affine certificate segments and 35 impossible
error-budget queries. Four pooled CT/CP pairs have positive floors at equal
printed J centers; two individual CP runs already contradict monotone shape.
Separate source/certificate checks and four exact phase replays pass. Coordinates,
regularity and printing boxes are conditional assumptions; physical RPM effects,
metrology, material attribution and native map admission remain open.

The [correlated modal-box successor](successors/modal-box-interior-v1/README.md)
now resolves all five previously unqualified interiors while preserving their
frozen parent outcomes. Its [findings](docs/results/2026/11-19/modal-box-interior-findings.md)
retain all 70 boxes: 36 certify every reading and 34 retain incompatible corners.
A separately authored box has compatible endpoints and an incompatible interior,
showing why corners alone are insufficient in general. New critical-root
arithmetic has a separate audit; legacy proof reuse is explicit. No material
calibration or complete parameter-error set follows.

The [nonlinear modal-consistency study](successors/modal-consistency-v1/README.md)
now derives the exact readout existence domain in the same stationary rod model.
Its [findings](docs/results/2026/11-19/modal-consistency-findings.md) retain all
560 newly authored finite corners: 451 physical and 109 incompatible. Of 70
boxes, 31 have all readings certified, 34 have an incompatible corner and five
retain unqualified interiors. Every box includes its physical source center.
Independent endpoint checks and four exact phase replays pass; no physical
material fit or complete parameter-error set is inferred.

The [two-frequency stationary inference study](successors/two-mode-inference-v1/README.md)
now adds a second correctly labelled mode to the earlier static/first-frequency
readout pair. Its [findings](docs/results/2026/11-19/two-mode-findings.md) derive
conditional exact-model uniqueness for rigidity, root support and inertia when
rod geometry/mass are known. All 35 cases pass, but 35 of 70 authored linear
error boxes exceed the step-size screen; 124 negative-inertia vertices remain.
Independent arithmetic and four exact phase replays pass. No physical material
fit, nonlinear noise bound or spinning-rotor qualification is established.

The [advancing-propeller study](successors/advancing-propeller-v1/README.md)
adds six published UIUC sweeps with 106 signed rows. Its
[findings](docs/results/2026/11-19/advancing-propeller-findings.md) distinguish
shaft-to-propulsive efficiency from static figure of merit. Four declared
coefficient-interpolant maxima lie between samples, one at a source knot and
one at the observed support boundary. All 98 positive-thrust points exceed
the ideal disk power comparator; printed rounding is compatible in all rows.
Independent arithmetic and four exact replays qualify representations, without
physical uncertainty, optimum, specimen identity or aircraft/material inference.

The [geometry-source comparison](successors/geometry-source-v1.0.1/README.md)
now retains six UIUC/APC geometry files and 207 source stations. Its
[findings](docs/results/2026/11-19/geometry-source-findings.md) quantify continuous
chord differences over the common radial span, with exact moments, crossings
and required uniform discrepancy allowances. All three maximum differences
occur at the outer endpoint. Original separator refusals and the explicit1.0.1
correction remain; no specimen correspondence, measured uncertainty, physical
angle equivalence or aerodynamic/structural prediction is inferred.

The [published static-propeller successor](successors/uiuc-static-v1/README.md)
now adds three UIUC coefficient sweeps with 48 rows. Its
[fixed prediction comparison](docs/results/2026/11-19/static-propeller-findings.md)
uses two low-RPM calibration levels and 14 higher levels per sweep. Neither
constant nor linear coefficients meet the authored 5% diagnostic in both CT
and CP for any curve; the line improves three channel maxima and worsens two.
Independent exact arithmetic, four replays and source-bound manifests pass.
Static ideal-disk figure-of-merit bounds remain separate from propulsive
efficiency, uncertainty, material properties and rotor qualification. Source
metrology and redistribution rights remain unresolved; old models are unchanged.

The [stationary root-inertia successor](successors/root-inertia-v1/README.md)
adds concentrated attachment inertia to the uniform torsion model. Its
[35-case findings](docs/results/2026/11-19/root-inertia-findings.md) verify
105 modes and 315 finite-element eigenvalue brackets. Seventy distinct
correlated parameter alternatives preserve the same static compliance and
first frequency: those two readouts cannot uniquely separate rigidity,
support stiffness and unknown root inertia. Five cases reject the massless
counterfactual; thirty admit it, sometimes with large apparent G bias.
No physical material identification or spinning-rotor qualification follows.
Current checks and preserved earlier sources are bound in the
[verification receipt](docs/results/2026/11-19/root-inertia-verification.json).

Native pilot/main replay and the full verifier now pass on Python 3.11 and 3.12.
The [restoration findings](docs/results/2026/11-18/native-replay-restoration-findings.md)
record the byte-preserving relocation of a postcapture analysis helper to
[`tools/`](tools/README.md), with frozen runtime code, protocols and inputs unchanged.
The [current verification](SOURCES.md#native-replay-restoration-verification)
keeps historical refusals separate from current execution evidence.

The [massless stationary root-compliance successor](successors/root-compliance-v1/README.md)
now quantifies material/support confounding in the earlier torsional observable.
Its [24-case findings](docs/results/2026/11-18/root-compliance-findings.md) show
that a 0.99% frequency reduction can create a 1.97% apparent G bias at support
ratio K L/GJ=100. A prospective static readout adds structural information under
known inertia, with poor conditioning near a perfect clamp. The new roots and
independent FE checks pass. At capture, legacy full replay/verifier refused an
already-existing extra analysis helper. Those historical refusals remain preserved;
the restoration above records the current passing checks.
No material identification, spinning-rotor validity or physical qualification follows.

The [delivered-power successor](successors/delivered-coolant-v1/README.md)
now enforces the original carrier and buffer inventories and buffer power before
calculating delivered shaft service and coolant temperature. Its
[36-condition findings](docs/results/2026/11-18/delivered-coolant-v1-findings.md)
prove unmet shaft demand in 18 conditions, leave 16 indeterminate and prove exact
service in two. Temperature passes in 35 and fails in one; 32 temperature-width
diagnostics remain unresolved. Six conditions are cooler than the required-demand
comparator, while failing requested service. The arithmetic cross-check shares
the new dispatch recurrence; physical maps, thermal calibration and full aircraft
validity remain open. No original design is resized or reselected.

The [continuous coolant successor](successors/continuous-coolant-v1/README.md)
now encloses 36 required-demand thermal conditions under original and authored
320 K ambients. Its [findings](docs/results/2026/11-18/continuous-coolant-v1-findings.md)
retain 35 model temperature passes, one failure and 21 unresolved width
diagnostics. Combining temperature with inherited buffer resources leaves
19 failures, 15 indeterminate conditions and only two passes of both
inequalities. Signed rejection and thermal storage are included. That frozen
version covers required-demand temperature; delivered-power trajectories are
computed separately above. Earlier studies keep their original scope and outcomes.

The [continuous energy/resource bounds](successors/continuous-buffer-energy-v1.0.1/README.md)
now retain all 18 native-map cases, with 15 legacy energy disagreements and nine
buffer-resource insufficiencies under the continuous model. Their
[findings](docs/results/2026/11-18/continuous-buffer-energy-v1-findings.md)
preserve one unresolved 1% width diagnostic and eight indeterminate resource
comparisons. The original adapter failure stays frozen. These bounds include
energy and power sizing but do not qualify thermal or complete aircraft/system
feasibility, reselect the native optimizer or validate physical component maps.

An [exploratory continuous-ramp buffer power screen](successors/ramp-envelope-v1/README.md)
now detects a 25.8% under-rating counterexample in the legacy midpoint solver.
Use its explicit `propulsion_ramp_envelope.screen` API for lower/upper power
bounds. It assesses buffer power only; the separate extensions above add energy
and thermal bounds. Full system integration remains open. The original API and
frozen studies below retain 0.1.1 semantics.

A separate [propeller/material screen](successors/propeller-material-v1/README.md)
now relates ideal disk power, blade geometry, rotation, nominal static stress and
stiffness. It uses explicit hypothetical isotropic properties and keeps actual
thrust capability, installed assembly mass, fatigue and flight qualification open.
The [partial NASA 6061-T6 reference](successors/nasa6061-reference-v1/README.md)
now supplies sourced density/stiffness over a bounded temperature interval;
its unqualified reference yield is excluded from the strength card, so full
propeller readiness remains denied.

The [spanwise blade mechanics successor](successors/spanwise-blade-v1/README.md)
adds nonuniform distributed flap loads, piecewise section stiffness/mass and
both stress limits at section interfaces. It reports nominal stress and
unprestressed compliance with source-bound partial material properties;
actual aerodynamic loading, qualified strength and rotor feasibility remain open.

The [centrifugal-stiffening successor](successors/centrifugal-stiffening-v1/README.md)
now couples axial prestress into static flap deflection. Its
[six-case findings](docs/results/2026/11-17/centrifugal-stiffening-v1-findings.md)
pass eighteen mesh solves and an independent bounded continuum calculation.
Lower compliance can accompany higher root normal stress; qualified strength,
fatigue life and physical rotor performance remain unknown. Earlier spanwise
and stress-history versions retain their original unprestressed semantics.

The [free-flap modal successor](successors/blade-modes-v1/README.md) now adds
consistent mass and centrifugal prestress across 13 authored speeds. Its
[findings](docs/results/2026/11-17/blade-modes-v1-findings.md) retain 117 FE
eigenpairs, 156 independent polynomial eigenpairs and 2,395 checks. The first
mode rises from 24.25 to 62.37 Hz, while both models show adjacent-grid crossings
with authored 2P/3P lines. These are unloaded-beam numerical diagnostics;
forcing, damping, shear/rotary inertia and physical rotor readiness remain open.

A [continuous-speed crossing successor](successors/blade-critical-speeds-v1/README.md)
now localizes the 2P/3P roots near 895.779/526.599 RPM and counts all roots in
the declared finite bases, with [148 independent checks](docs/results/2026/11-17/blade-critical-speeds-v1-findings.md).
A separate analytic followup proves the continuum-model count of zero 1P,
one 2P and one 3P crossing for the recorded parameters. Fine root locations
remain numerical; actual forcing, damping and physical resonance remain unknown.

The [authored forced-response successor](successors/blade-forced-response-v1/README.md)
now evaluates60 zero-mean harmonic load/damping conditions near those roots,
with180 FE solves,180 independent polynomial solves and2,583 checks. Its
[findings](docs/results/2026/11-17/blade-forced-response-v1-findings.md) retain
two of60 one-newton conditions and all60 derived50N alternatives outside the
authored linear regime. Exact field-bound readback and dual-runtime replay pass;
measured loading/damping, continuum-response errors and rotor qualification remain open.

The [rotating Rayleigh successor](successors/blade-rayleigh-v1.0.1/README.md)
now adds both sectional rotary mass and its spin-stiffness term. Its
[findings](docs/results/2026/11-17/blade-rayleigh-v1-findings.md) preserve a failed
coarse-mesh v1 audit and a finer-mesh successor that passes3,087 checks without
loosening gates. The2P/3P estimates shift by about-0.057/-0.024RPM and matched
complex responses change by up to1.04%;regime classifications persist. Shear,
physical calibration,continuum errors and assembled-rotor qualification remain open.

The [two-field shear successor](successors/blade-shear-v1/README.md) now adds
independent section rotation and shear flexibility under three authored Poisson
ratios. Its [findings](docs/results/2026/11-17/blade-shear-v1-findings.md) pass
3,955 checks across27 crossing cases and84 unit-force conditions. At the central
assumed ratio,the2P/3P roots shift about-0.124/-0.063RPM versus Rayleigh and
matched complex response changes reach2.25%;regime classifications persist.
Shear properties,loads and damping remain hypothetical or unqualified inputs.

A [material-identifiability successor](successors/blade-identifiability-v1/README.md)
now proves the model's common E/G/density scaling ambiguity and G/shear-factor
ambiguity. Its [findings](docs/results/2026/11-17/blade-identifiability-v1-findings.md)
show a central two-group condition number near 52,371, with 1,477 checks and
216 exact linearized error-box vertices. Numerically precise 2P/3P crossings
do not identify four independent material/section parameters. No measured
properties or physical confidence intervals are inferred.

A [torsional-observation successor](successors/torsion-observation-v1/README.md)
now adds a separate nonrotating Saint-Venant frequency and independent Prandtl
section bounds. Its [findings](docs/results/2026/11-17/torsion-observation-v1-findings.md)
pass 2,862 checks and 720 exact local vertices. With a known torsion factor,
the central authored nu-error radius drops to 0.0000386; a hypothetical 1% factor
error raises it to 0.0134. Common material scale and unconstrained geometry/model
factor ambiguities remain; this is not measured calibration or spinning torsion.

A [shared-geometry successor](successors/shared-geometry-v1/README.md) now applies
span,thickness,chord and hub-radius errors jointly to all three observables.
Its [findings](docs/results/2026/11-17/shared-geometry-v1-findings.md) pass 1,958
checks and 5,040 exact local vertices. Common length calibration cancels from
the local nu ratio,while independent authored 0.1% dimension errors raise its
central radius to 0.00537. Large shear-correction radii,free geometry ambiguities
and absent metrology retain the nonlinear and physical-calibration limits.

An [isolated centrifugal section-torsion successor](successors/spinning-torsion-v1/README.md)
now closes nonlinear static pitch before computing the first torsional
frequency in 36 authored conditions. Its
[findings](docs/results/2026/11-18/spinning-torsion-v1-findings.md) pass 762
audit checks with continuous equilibrium and Rayleigh/Temple frequency bounds.
At central nu and 12,000 authored RPM, the frequency rises about 7.77% at
zero root pitch and falls about 8.43% at 90 degrees; the equilibrated 45-degree
case differs from frozen pitch by about 1.36%. These isolate one centrifugal
effect under quadratic Saint-Venant elasticity. Tension-twist, axial, warping
and flap/lag/aeroelastic coupling remain omitted and are not proved negligible;
no material calibration or rotor qualification follows.

The [quasistatic prestressed-torsion successor](successors/prestressed-torsion-v1.0.1/README.md)
now adds tension-torsion and cubic rigidity under a prescribed reference
centrifugal load. Its [36-case findings](docs/results/2026/11-18/prestressed-torsion-v1-findings.md)
pass 764 audit checks but retain nine failures of the inherited authored
small-normal-strain screen, all at 12,000 RPM. Mean extension stays below the
threshold while the root witness exceeds it. At central nu, 6,000 RPM and
90 degrees, adding prestress reverses the isolated model's frequency decrease
into a small increase versus stationary torsion. Version 1.0.1 corrects only
summation portability; the original v1 replay failure remains preserved.
That quasistatic version omits axial inertia; extension feedback and full
rotor/physical qualification remain open.

The [two-field axial-inertia successor](successors/axial-torsion-v1/README.md)
now restores axial kinetic energy under the same reference dead load. Its
[findings](docs/results/2026/11-18/axial-torsion-v1-findings.md) pass 4,239 audit
checks across 108 finite matrices and bound the continuum first-frequency
reduction below 57.852 parts per million overall, or 2.790 for the 27 cases
passing the inherited static strain screen. Those are conditional model bounds.
Twenty-seven cases have exact first-frequency equality at zero coupling;
nine have strict continuum softening. Tiny finite shifts at 1,200 RPM remain
numerically unresolved. Higher continuum point frequencies, displacement-load
feedback in that version, full rotor physics and physical calibration remain open.

The [displaced-radius successor](successors/centrifugal-feedback-v1.0.2/README.md)
now retains radial extension in centrifugal load and its negative axial
dynamic tangent. Its [findings](docs/results/2026/11-18/centrifugal-feedback-v1-findings.md)
enclose36 new model equilibria with4,034 audit checks. Root tension increases
by less than0.503% relative to reference load overall;the27 authored static
passes and9 failures persist. Broad continuous first-frequency bounds prove
positivity,while540 indexed finite root enclosures have separate matrix-only
scope. Original quadrature and intermediate zero-spin parity failures remain
immutable;the final correction retains finite roundoff and uses analytic
zero-spin root controls. Full rotor,physical and material qualification remain open.

The [continuous-spectrum successor](successors/continuum-spectrum-v1/README.md)
now resolves that model's first-frequency comparison using source static
errors,whole-cell differential residual bounds and a second-eigenvalue lower
bound. Its [findings](docs/results/2026/11-18/continuum-spectrum-v1-findings.md)
pass1,090 audit checks over36 pairs,72 continuous frequency enclosures and144
proof refinements,with108 nominal flux-shooting controls. All27 nonzero-spin
conditions increase;the other9 have exact zero-spin identity. Among27 static
passes,18 increase and9 are identities;all9 static failures remain failed.
The increase is below35.576ppm in the static passes. This verifies the stated
continuous models,without physical calibration or qualified rotor/material claims.

The [fixed-point stress-history producer](successors/blade-stress-history-v1/README.md)
now exports signed nominal stress for explicitly authored closed duty blocks.
Its [AE-05 consumer](https://github.com/alvarovillalbaa/propulsion-durability/blob/50136499fece3cafe69a03ee9a246b0f94915d47/successors/closed-blade-cycles-v1/README.md)
independently reconstructs section equilibrium and counts cycle ranges/means
without importing this repository. Equal peaks and mean flap load can conceal
different cycle exposure; qualified fatigue damage and life remain unknown.
The [verification receipt](docs/results/2026/11-16/blade-stress-history-v1-verification.json)
binds the first handoff and source freeze.

The [thermochemical reference chain](successors/thermochemical-chain-v1/README.md)
consumes four pinned EN-02 artifacts and independently closes shaft/DC work,
rejected heat, entropy generation and reactive-mass histories. It distinguishes
LHV/HHV efficiency, oxygen supply and retained water at fixed standard states.
Its 72-case study is a chemical subledger; installed-system sizing remains open.

The separate [gas-pressure conditioning study](docs/results/2026/11-17/gas-pressure-findings-v1.md)
consumes 18 EN02 temperature/pressure artifacts and closes 36 same-temperature
work/heat/entropy rows. Reversible conditioning cancels the gross pressure-work
change; explicit authored directional efficiencies add lost work. Exact replay
and independent arithmetic verification pass, with real feed heating, gas
nonideality, equipment performance and installation still unqualified.

The [common PR conditioning successor](successors/cubic-pressure-conditioning-v1/README.md)
now consumes the coherent EN-02 pure-fluid residual reference and closes another
36 work/heat/entropy rows. Its [findings](docs/results/2026/11-17/cubic-pressure-conditioning-v1-findings.md)
pass 2,052 independent path-integral checks and exact report replay on Python
3.11 and 3.12. Reversible pressure changes again cancel at matched endpoints;
authored losses lower net work. Real-gas enthalpy changes remain in heat accounting.
Physical accuracy, actual air, feed thermal preparation and installed equipment
performance remain unqualified.

A [new fatigue-source readiness note](docs/results/2026/11-17/6061-fatigue-source-readiness-v1.md)
preserves a published 6061 coupon candidate whose stress definition and missing
tabulated outcomes need resolution before fatigue-model transfer.

AE-03: offline propulsion-chain accounting for five shaft-driven branches:
battery electric, conventional fuel combustion, conditional compatible SAF,
hydrogen fuel-cell electric with a buffer, and conceptual hydrogen combustion.
Supply your own versioned hypothetical cards and common mission profile to obtain
mass/volume ledgers, source energy, heat, reserve use and explicit constraints.
This release is a synthetic sensitivity workbench, not an aircraft or fuel approval.

Python 3.11–3.12, standard library only; no installation:

```sh
PYTHONPATH=src python3.12 -m propulsion_architectures evaluate examples/evaluate.json
PYTHONPATH=src python3.12 -m propulsion_architectures optimize-buffer examples/optimize-buffer.json
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
PYTHONPATH=src python3.12 scripts/study.py replay pilot
PYTHONPATH=src python3.12 scripts/study.py replay main
PYTHONPATH=src python3.12 scripts/analyze.py main --check
PYTHONPATH=src python3.12 scripts/diagnostics.py --check
PYTHONPATH=src python3.12 scripts/export.py --check
PYTHONPATH=src python3.12 scripts/verify.py
PYTHONPATH=src python3.12 scripts/check_source_export.py --python python3.11
git diff --check
```

The authoritative frozen v2 study completed 3,264 evaluations across 96 profiles: 2,240
conditional and 1,024 infeasible. Buffer optimization did not meet its 2% mass
improvement threshold. See the [thesis](reports/thesis.md),
[acceptance map](docs/references/acceptance.md) and [source register](docs/provenance/original-register.md).
All frontiers, paired effects, break-even brackets and technology thresholds
are in `results/main-v2/analysis.json`. Portable system cards are in
`examples/system-cards-v2.json`; their required applicability checks remain explicit.

The [model reference](docs/references/model.md) defines every boundary and API.
The [original spec](docs/provenance/AE-03-propulsion-architectures.md) owns scope.
Source facts are separate from invented component maps and chosen mission
segments. Local Storage Guard fails its reserve; no new environment is installed.
Human research review is deferred by the explicit user instruction. Code and
documents are delivered privately with no redistribution license assigned.

FND-01 exchange checking requires its released validator and pinned validation
packages, already available read-only in the development machine. Run with a
compatible existing Python interpreter, without installing anything:

```sh
PYTHONPATH=src python scripts/check_contracts.py --contracts-repo ../research-contracts
```

Runtime and standalone examples need no FND-01 checkout. Pilot/main outcomes and
freezes are immutable. Future experiments use a new version and preserve prior
results. The current runner only provides the already frozen pilot/main IDs;
`freeze` or `run` refuses to overwrite existing records. Version 0.1.1 corrects
instantaneous buffer peak-power sizing. The superseded v1 source and outcomes
remain unchanged and replayable in `experiments/history/v1-source.tar.gz`.
Current commands select v2; the source-export check replays both lineages.

Use the [portable export launcher](tools/portable-export.md) to replay
archived verification commands on systems with a different temporary directory.

[References](REFERENCES.md) · [Sources](SOURCES.md) · [Evidence limits](GAPS.md)
