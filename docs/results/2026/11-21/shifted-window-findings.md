# Beam RMS conclusions with uncertain observation timing

Last updated: 2026-11-21

The [shifted-window successor](../../../../successors/shifted-window-v1/README.md)
extends the same undamped fixed-spin beam to **every observation start a>=0**
and **every real duration above a stated cutoff**. All 72 resolved parent budget
conclusions within the declared 1D source domain are guaranteed from three
mathematical forcing cycles onward: eight budget certificates and 64 refutations.
These are sufficient bounds of a conditional model, not actual minimum physical
observation times, stress limits or material-life qualification.

## What changes when a window moves

The initial condition remains zero incremental displacement/velocity at load
onset. Moving the observation start does not reset that state. The free modal
component persists in this undamped model; the cutoff concerns averaging length,
not a settling time. The actual sine-reference energy is

```
I(a,T)=T/2-sin(nu*T)*cos(2*nu*a+nu*T)/(2*nu).
```

It equals T/2 at every exact half-cycle duration, for every start. For arbitrary
duration it need not. The [derivation](../../../../successors/shifted-window-v1/derivation.md)
controls both that denominator and the modal cross integrals. With accepted
source bounds, beta=nu^2/ell<1 and r=nu*T/(2*pi), it yields

```
H=P*S+8*P^2/(1-beta), B=H+S^2,
|R_(a,T)^2-L^2| <= B/(2*pi*r-1), 2*pi*r>1.
```

At exact half-cycle lengths the stronger H/(2*pi*r) applies. A lower duration
boundary that happens to be a whole cycle does not make every longer real
duration a whole cycle. The continuous-tail family keeps the general reference
correction. The result covers the continuum of starts and lengths analytically;
no phase grid is used as coverage evidence.

## Complete source cohort and timing results

All 26 views, 156 queries and 468 original budget roles remain. Eight duration
boundaries and two window families produce 2,496 windows and 7,488 budget roles:
190 certificates, 1,196 refutations, 630 unresolved and 5,472 unavailable roles. Missing
NASA loads,zero aerodynamic patterns,zero sine frequencies and queries not below
the certified first mode retain their separate labels. No source domain is
promoted. The 42 conditional queries have 672 bounded window roles.

The 72 source-domain parent conclusions have the following sufficient thresholds:

| Window family | Registered integer units needed | Parent roles |
|---|---|---:|
| Half-cycle sequence, r=k/2 | k=1 | 48 |
| Same half-cycle sequence | k=2 | 12 |
| Same half-cycle sequence | k=5 | 12 |
| Every real length from N cycles onward | N=1 | 48 |
| Same continuous-duration tail | N=2 | 12 |
| Same continuous-duration tail | N=3 | 12 |

Thus exact half-cycle sequences need at most 2.5 cycles under this bound. For
arbitrary real lengths, three cycles suffice for all 72 roles. This latter result
is implied by the preregistered continuous cutoff certificates;three was not
added as an extra sampled grid case after outcomes.

| Observation class at one cycle | Certified | Refuted | Unresolved |
|---|---:|---:|---:|
| Earlier onset-aligned whole-cycle study | 8 | 64 | 0 |
| Fixed one-cycle length, every start | 8 | 52 | 12 |
| Every start and every real length >=one cycle | 8 | 40 | 24 |

The 24 newly unresolved roles at a one-cycle lower boundary are losses of a
conservative certificate, not demonstrated short-window physical failures.
Longer windows restore all old conclusions under the larger quantifiers.

Across the whole mathematical cohort, each timing family has 116 finite sufficient
cards and 10 parent gaps. The paired families retain 936 cards, including all 684
unavailable cards and 20 copies of the ten unresolved source roles. The 44 resolved
roles outside the source domain remain outside; their largest continuous integer
boundary is 171 cycles and gives no physical admission.

The continuous cutoff r0=(1+B_upper/margin)/(2*pi_lower) is inclusive for
certification and strict for refutation. At the latter endpoint the registered
lower equals the budget, so it cannot refute. Every integer threshold and its
predecessor are checked. No exact phase supremum or actual minimum observation
duration is claimed.

## Controls,verification and boundaries

An authored one-mode control with modal frequency twice forcing frequency gives
squared RMS about 0.1782994 or 0.9328117 for the same quarter-cycle duration at two
different starts. These lie below and above the common long-time value 5/9.
They demonstrate phase dependence,not a measured blade response or phase maximum.

Twenty-four T2 controls pass per runtime. Four exact study/audit replays pass
Python 3.11/3.12. Separate coefficient algebra, integer ceiling checks and searched
thresholds reconstruct every source identity, enclosure, budget decision and timing
card without importing the primary kernel or study. Nineteen scientific
corruptions are refused,including a coherently regenerated complete report with
understated constants. Six derived FND-01 artifacts pass with 18 tamper and three
source-reference graph refusals. Six tables retain 11,222 rows and 107,666 cells.

The [owner receipt](shifted-window-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/shifted-window-verification.json)
bind scientific inputs,all outputs and preservation checks. Accepted P/S/L,
continuum frequency,true-pi and period proofs are reused in place;no old beam,
mass,residual or eigenvalue solve is regenerated. Both arithmetic paths share
Fraction,source IO and the written theorem. There is no formal proof checker,
independent human review or physical confirmation.

Nine native checks preserve 28 units/runtime, 272 pilot and 3,264 main slots,
3,536 sizing ledgers, 30,400 Decimal diagnostics and 45 FND records. Earlier unsupported
buffer and empirically inconclusive SAF outcomes remain. Source images,protocols,
failed/corrective versions and all older beam results are unchanged.

The old rational pi_token spin/forcing operator remains exact as declared.
Mathematical periods use true pi,without silently cancelling them into a physical
RPM clock. No measured geometry/material/support,forcing,initial state,damping
or timing is newly qualified. Rotor spinup,aeroelasticity,stress,fatigue and
native/consumer admission remain open. No empirical body,measurement,environment,
hardware action,publication or recovered-laptop merge occurred. Fresh source
export and installation remain storage-gated.

Next: independently supported geometry/material/support and synchronized
force,initial-state,damping and clock evidence before a physical rotor comparison.
Exact transient or sharper phase-window optimization would require a separately
registered study and must preserve these conservative results.
