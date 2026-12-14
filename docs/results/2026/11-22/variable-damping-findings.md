# AE03 common energy decay for all admitted damping histories

The old homogeneous-energy proof allowed an unknown constant alpha,tau pair
in a rectangle. Substituting time-dependent coefficients into its Lyapunov
functional would add a derivative or jumps of the damping form. This successor
instead proves a common time-independent estimate for every bounded measurable
history in the same rectangle. All 204 operator families, 312 view roles and
936 energy targets remain. Sources and earlier outcomes were exposed before
registration; this is exploratory mathematical extension, not new specimens.

The [reference](../../../../successors/variable-damping-v1/reference.md) fixes
Cmin at the lower rectangle corner. For D(t)=C(t)-Cmin it bounds the mixed
term by |D(u,v)|^2<=q*K(u,u)*C(t)(v,v), with q from the full damping spread.
A scalar two-form quadratic inequality then gives one common Lyapunov rate.
The discriminant is evaluated with an outward root and stable rationalization;
no beam eigenmode truncation, history sampling or time-grid upper is used.

All 187 positive-lower-damping families have uniform exponential energy decay
under arbitrary variation, including abrupt switching without a dwell bound.
The other 17 contain the identically undamped history, so no contraction below
one can hold uniformly over their whole history class. This does not mean that
every other history fails or that those beams are unstable.

The 858 sufficient all-future target roles comprise 495 retaining the declared
1D domain, 297 outside-domain and 66 numerical-benchmark roles. These correspond
to 165/99/22 decaying view roles. All 78 undamped-history target obstructions
remain. The 26 source views alias 17 operator/speed pairs; they are not new
independent measurements or an expanded physical validation cohort.

For each positive initial energy, E(t)/E(0)<=min(1,P*exp(-r*t)). The least
integer k with P<=2^k gives a sufficient T=(k+n)/r for every real t>=T and
target 2^-n. Three registered common witnesses are compared exactly, with
source-order tie breaking. Zero initial energy stays zero. The table shows
outward six-decimal ranges over 17 operator/speed families for target 1/1024.
Units are seconds in the authored model, not calibrated physical settling times.

| Alpha interval | Tau interval | Sufficient model-time range for E/E0<1/1024 |
| --- | --- | --- |
| [0, 0] | [0, 0] | No uniform contraction: undamped history |
| [0, 0] | [1/100000, 1/1000] | [48.707696, 33840.672714] |
| [0, 0] | [1/1000, 1/100] | [0.636623, 342.046952] |
| [1/10, 1] | [0, 0] | [110.058156, 113.820414] |
| [1/10, 1] | [1/100000, 1/1000] | [33.896652, 113.655654] |
| [1/10, 1] | [1/1000, 1/100] | [0.634361, 86.866210] |
| [1, 10] | [0, 0] | [11.058398, 15.922554] |
| [1, 10] | [1/100000, 1/1000] | [9.139559, 16.155317] |
| [1, 10] | [1/1000, 1/100] | [0.614861, 15.619150] |
| [10, 100] | [0, 0] | [1.160866, 20.452261] |
| [10, 100] | [1/100000, 1/1000] | [1.166729, 21.845285] |
| [10, 100] | [1/1000, 1/100] | [0.479014, 20.503364] |

A worked algebraic control uses M=I, K0=diag(2,5), K=[[3,1],[1,6]], which
do not share stiffness/damping modes. L=L0=2 and eta=7/17 satisfy the form
bounds. For alpha in [1/10,1] and tau in [1/100,1/10], d=3/25, h=27/50,
zeta=9/10 and q=243/500. The tests check every principal minor of the full
four-state Lyapunov comparison matrices and dissipation matrices at all four
parameter corners. Affine dependence on the damping coefficients and convexity
of positive semidefinite matrices extend that toy check to its rectangle.
This is an authored noncommuting algebraic control, not a beam experiment.
At zero rectangle width the formulas recover the old constant-parameter rate,
prefactor and candidate horizons exactly; positive source rectangles have
nonzero widths, so this is not an invented source-data parity count.

Scientific code and the [protocol](../../../../successors/variable-damping-v1/protocol.json)
were frozen before the first complete matrix. First study/audit and full
Python 3.11.16/3.12.14 replays agree exactly. The separate reader rebuilds all
561 common witnesses, 1,683 candidate horizons and 936 view-target joins using
binary roots, an expanded discriminant and alternate determinant identity.
Old geometry/spectral constants remain pinned premises, not new integration
or eigenvalue solutions. Source data, Fraction, strict I/O, metadata, scalar
root caches and written theory are shared. There is no formal proof checker
or independent human mathematical review.

The [analysis](variable-damping-analysis.json) binds four complete tables,
2,013 rows/26,718 cells. Twenty-seven controls per runtime, 32 corrupted full
report refusals with a separate reconstruction each, ten derived FND artifacts
with 30 generic and three graph/evidence refusals, and nine native commands
pass. Native evidence retains 28 unit tests per runtime, 3,536 accounted sizing
ledgers and 45 FND records. The old buffer-optimization negative conclusion and
conditional/inconclusive fuel evidence remain unchanged. See the
[development note](variable-damping-development-note.md) and
[owner receipt](variable-damping-verification.json).

All histories are authored constitutive sensitivities. Source material cards
have either identically zero viscosity or a strictly positive lower viscosity;
no intermittently degenerate-viscosity existence claim is needed for this
cohort. Actual material histories, coefficient bandwidth, initial energy and
physical damping calibration are unidentified. No steady phasor/onset guarantee
is transferred to arbitrary damping variation. Energy fractions differ from
amplitude fractions and relative forced-error budgets. Geometry, mass, stiffness
and spin remain fixed; spinup, thermoelastic changes, aerodynamic feedback,
pointwise stress, fatigue, optimal/physical settling and rotor qualification
remain open. No empirical source body, measurement, native/consumer admission,
environment, source copy, publication, hardware authority or laptop merge.
Fresh source export/install remains storage-gated.

Next: connect this broader history class to independently calibrated damping
and initialization, or separately register variable stiffness/spin with its
additional energy terms. Preserve the fixed-spin scope of every old result.
