# Initial conditions change the long-time error functional

The [frozen successor](../../../../successors/sine-onset-v1/README.md)
adds a zero-incremental-displacement/velocity initial state to the inherited
fixed-spin beam under q(x)sin(nu*t). Constant body-load equilibrium remains a
background. This is load onset at fixed spin; no rotor spinup is reconstructed.
The [derivation](../../../../successors/sine-onset-v1/derivation.md) includes
the homogeneous wave needed to cancel the particular solution's initial
velocity. That contribution persists in this undamped model.

For positive frequency below the first mode, define g by(K-nu²M)g=q and y0 by
K*y0=q. The exact long-time relative RMS identity is

    RMS²=(||g-y0||_K²+nu²*||g||_M²)/||y0||_K².

The denominator is the mean-square quasi-static sine signal; the factors1/2
cancel. This supplies no finite-time averaging accuracy or convergence rate.
A separate all-time upper uses the constant static amplitude in its denominator.
It does not divide by an instantaneous sine norm at its zeros. No exact
trajectory peak,displacement,stress or fatigue tolerance is inferred.

All **26 source-speed views,156queries and468budget roles** remain. At0.1/rev,
all **14 nonzero source patterns refute the1% RMSbudget**, while their accepted
particular-only errors met1%. The eight such patterns within the old declared
one-dimensional source domain also all refute1%;the other old outside-domain
labels remain. At5%,13of14refute and one remains unresolved;all14certify10%.
These are consequences of a new temporal input/initial state and functional,
not a correction to the old particular-response results or a measured rotor error.

At the uniform1500rpm,one/rev view,the outward RMSinterval is
**[1.384478,1.385234]**, versus accepted particular-amplitude error
[0.761628,0.762383]. An RMSratio above1 is permitted. It is an energy-norm
ratio within the written beam model,not an observed displacement or material
failure measure. At one/rev,12of14nonzero patterns refute10% and two remain
unresolved;old outside-domain cases are never promoted to validated rotors.

Across all468roles:

| Disposition | Roles |
| --- | ---: |
| Source-pattern RMSbudget certified | 14 |
| Source-pattern RMSbudget refuted | 102 |
| Source-pattern RMSbudget unresolved | 10 |
| Not below certified first mode | 84 |
| NASAspatial pattern not supplied | 36 |
| Zero aerodynamic pattern:relative denominator undefined | 54 |
| Exactly zero sine frequency:relative RMSundefined | 168 |

The last row contains56queries:sin(0*t) vanishes identically,as does the
quasi-static sine,so the relative RMSis0/0. The old zero-frequency amplitude
identities are retained and supply no RMSbudget pass. Their continuous
positive-frequency limit0 is a separate mathematical statement. Overall,
28old particular passes become new RMSrefutations;168old zero-frequency
identity passes have the new undefined RMSdisposition. No role is dropped.

The sharp worst-spatial-load RMSnorm is sqrt(r*(1+r))/(1-r),r=nu²/lambda1.
Its low-frequency leading order is proportional to nu;the old particular
error is proportional to nu². The worst-load lower cannot refute an individual
source pattern. Only its upper caps the new source-specific upper. The source
lower instead combines accepted particular-error bounds with new mass norms.

All **126 positive-frequency states** at p2/4/6are reconstructed against
their old exact coefficient/form/energy-residual hashes. New mass norms use
**21 forms** with at most12degrees of freedom. The primary reuses frozen
polynomial assembly/forward solves/antiderivative residuals;the separate audit
reuses frozen rational quadrature/reverse solves/nested residual quadrature.
They agree on every new exact mass hash and80bit scalar enclosure. Integer
isqrt and independently written Newton roots check the scalar RMSrecipes.
Accepted old static/particular/eigenvalue proofs remain reused evidence;
old zero-frequency dynamic states and every older extension are not globally
recomputed. Shared source conversion,Fraction,record IO and written theory
remain explicit. This is not a formal proof checker or physical validation.

The [analysis](sine-onset-analysis.json) and five CSVtables retain **797rows
and7,876cells**, including every intermediate three-level onset intersection,
all unavailable roles and all old/new budget comparisons. The
[owner receipt](sine-onset-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/sine-onset-verification.json)
record24controls per runtime,exact study/audit replays on Python3.11/3.12,
14whole-report corruptions,four mass-certificate corruptions and six scalar
RMSprojection corruptions refused. Six derived FNDenvelopes retain18generic
and three source-lineage refusals. The graph reopens five old reports and
all126identity links;it does not repeat the mass solve. FNDverifies structure
and bytes,not physical truth.

Nine native commands retain28tests per runtime,272pilot/3264main attempts,
3,536Decimal sizing ledgers,30,400diagnostic intervals and45native FNDrecords.
All prior failures,display corrections,source domains and negative sizing
hypotheses remain. Root tests,24repository diff checks,frozen metadata and
other repository identities/statuses are checked separately.

The [Penn State oscillator reference](https://mechanicsmap.psu.edu/websites/16_one_dof_vibrations/16-4_undamped_harmonic/16-4_undamped_harmonic.html)
and MITnotes linked in the derivation were read for mathematical context.
No empirical forcing,initial state,damping,material or new measurement was
acquired. All old authored inputs/outcomes were exposed before freeze;there
is no holdout or external preregistration. The physical source/geometry/support
and numerical NASAboundaries remain those of the parents.

Start Storage Guard:10.5GiB free versus34.0GiB required. Existing compatible
stdlib runtimes were reused read-only;no environment,dependency,worktree copy
or large build was created. Fresh gitless export/installation remain
storage-gated. Physical damping,forcing/initial-state metrology,spinup,
gyroscopic/Coriolis,shear/rotary inertia,aeroelasticity,stress/material life
and rotor/native consumer applicability remain unverified. No hardware,
operation,publication or recovered-laptop merge occurred. The full
research-portfolio goal stays active.
