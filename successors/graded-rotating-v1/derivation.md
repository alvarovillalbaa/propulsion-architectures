# A graded mesh and an explicit adaptive stopping certificate

The parent [rotating-extrema derivation](../rotating-extrema-v1/derivation.md)
owns the unchanged step-potential comparison, layer condensation, positive-series
tails and continuous moment integrals. This stage reuses its hash-pinned
arithmetic, left/right solvers and scoring/source APIs. It changes the spatial
grid and adds a stopping/intersection controller. All old scientific code and
first outcomes remain unchanged.

## Exact nesting within the new graded family

For each original section [a,b], put t=j/n and
x_j=a+(b-a)(2t-t²). The map is increasing on [0,1], its endpoint values are
a,b, and each finite cell has positive length. Cell lengths decrease toward the
section's outboard end. When n doubles, x_j at n equals x_(2j) at 2n exactly.
The n=128,256,512,1024 meshes therefore form a nested rational family.

Centrifugal N is decreasing on each original section, so its outboard/inboard
endpoint values continue to give exact lower/upper step potentials. Subdivision
raises the lower potential and lowers the upper potential. The parent's positive
inverse comparison makes the corresponding endpoint enclosures nest. The same
argument works through original positive-stiffness/mass interfaces; no section
is moved or smoothed.

The older uniform64 grid and first graded128 grid are different families. No
pointwise nesting between them is assumed. Each separately encloses the same
fixed-model endpoint. Their interval intersection is therefore another valid
enclosure. Every later published bound is the intersection of the parent bound,
all preceding graded published bounds and the new candidate bound. Empty
intersections are refused rather than repaired.

## All-class stopping

An operator card consists of exact radial geometry, EI and mass/prestress. Source
cases with the same card can share unit influences, while their aerodynamic
loads, fixed body loads, class statuses and outputs stay distinct. There are five
inherited cards, each at1500and3000RPM: ten adaptive chains. Every chain starts
at128, advances through the declared prefix of256,512,1024and stops at its first
level where every available minimum/maximum endpoint of every associated source
case/cap class satisfies

```text
(upper-lower)/max(abs((upper+lower)/2),1e-12m) <= 0.01.
```

Infeasible cap/moment classes remain recorded. Original outside-domain labels
do not remove a case from the numerical stopping condition. If the maximum level
still leaves a wide interval, the first result retains that unresolved state.
This is a numerical resolution screen, without physical feasibility or statistical
coverage meaning. The source cases and parent outcomes were already exposed.

## Recorded evidence and audit

Every computed level retains a separate bounded canonical operator payload and
its original gzip container. A catalogue binds hashes, lengths and paths. One
operator is decoded at a time; neither older evidence trees nor frozen source
code are copied. Exact replay preserves container bytes and compares canonical
payloads rather than regenerating gzip headers across runtimes.

The primary constructs graded cells through the inherited prestress polynomials
and eliminates from the root. The audit constructs coordinates independently as
b-(b-a)((n-j)/n)², integrates outboard mass directly and eliminates from the tip.
It verifies every node/grid/score, exact intersections, complete membership and
the first eligible stop. Both controllers explicitly reuse the parent's pinned
arithmetic, layer/moment routines and numerical APIs. This is not an independent
arithmetic library, a formal proof checker or new empirical confirmation.

The boundary is unchanged: F and M are prescribed aerodynamic force and external
first moment about the root; the body load is fixed across candidate shapes.
Elastic root reaction also includes centrifugal restoring. Unit-adjoint nodes
have units1/N, tip influence m/N and loaded endpoint results m. Three old source
outside-domain labels remain. No physically qualified load, material, RPM range,
rotor, fatigue or aircraft conclusion follows from a narrower numerical interval.
