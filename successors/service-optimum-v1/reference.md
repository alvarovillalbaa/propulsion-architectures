# Whole-class efficiency enclosures with positive service

Retain the [positive-service class](../positive-service-v1/reference.md), all
432 source queries and 1,728 floor views. Only the 350 admitted views receive
new efficiency optimization. The 110 capacity refusals and 1,268 source
incompatibilities remain unchanged. The source bodies, error/regularity
hypotheses, positive observed J support and authored dimensionless floors are
already exposed. They are not new measurements or physical mission requirements.

## A continuous upper relaxation

At a service-qualified point let J*T>=sigma>0, and ask whether eta>r for
0<r<1. Ideal power implies T<B, where

    B=(pi/2)*J²*(1-r)/r².

Source thrust/power intervals then require all of

    Thi>0,
    J*Thi>r*Plo,
    Tlo<B,
    Plo<(pi/2)*J³*(1-r)/r³,
    J*Thi>=sigma,
    sigma<(pi/2)*J³*(1-r)/r².

The source-service equality is permitted. Replacing it by a strict inequality
would discard admissible boundary points, including an isolated capacity point.
The other inequalities are strict because the queried efficiency exceeds r.

These conditions permit a positive t within the source interval, at least
sigma/J, strictly greater than r*Plo/J and strictly smaller than B. The accepted
all-thrust/Phi theorem supplies enough upper power locally. This is a pointwise
relaxation; the choices at different J do not thereby form complete admitted
functions. The upper argument needs only necessity. Actual lower witnesses
are checked as complete curves separately.

On a common affine cell, each complementary inequality is a polynomial of
degree at most three. To exclude eta>r at every J, cover the entire closed
support by nonnegative complementary polynomials, except that
sigma-J*Thi must be strictly positive on its leaf. Source-service equality
cannot act as an exclusion. An upper pi enclosure makes the ideal-load
exclusions conservative. A strict lower dual uses the opposite pi enclosure,
with source-service polynomial allowed to equal zero.

The primary subdivides rational intervals and checks exact signs at endpoints
and rational/quadratic-surd stationary points. It probes source-service
quadratic vertices so an isolated rational capacity point is not missed.
The separate audit checks affine/quadratic minima and cubic concavity directly,
including the different strictness rule. Cover leaves must partition every
original cell without gaps or overlaps. This is a continuous-J proof, not a
grid screen. Bisection brackets the pointwise relaxation within 2^-20 efficiency.

## Complete lower curves and a whole-class gap

Use the final pointwise lower-dual location x and its ratio r. Define

    bottom=max(Tlo(x),sigma/x,r*Plo(x)/x,0),
    top=min(Thi(x),pi_lower*x²*(1-r)/(2*r²)),
    t=(bottom+top)/2.

The dual makes this a valid positive source anchor with x*t>=sigma. Construct
the extremal anchored thrust/power functions from the accepted extension
theorem. Minimize anchor CP by complete-curve gate bisection to 2^-32 CP.
The upper endpoint supplies a full curve with source bounds, slope/shape,
continuity, exact anchor values and globally strictly positive CP. A strict
lower-point obstruction checks the opposite bracket, unless the source lower
endpoint is exactly admitted.

The new actual anchor efficiency is a whole-class lower bound, even if it lies
below the pointwise relaxation. Keep the inherited complete lower witness too,
so the final lower bound cannot worsen. The new full cover bounds the whole
class from above and cannot worsen the accepted parent upper bound. The gap
between those quantities encloses the service-constrained class peak supremum.
A gap at most 1e-4 receives a numerical-resolution label. Larger gaps stay
unresolved; no exact optimum or globally maximizing curve is claimed.

## Replay and proof dependencies

The [protocol](protocol.json) freezes the constructor, service-aware branch
logic, anchor rule, tolerances and 30 authored controls before the new matrix.
All upper leaves are retained in a compressed canonical JSON payload. Exact
logical replay compares decompressed canonical bytes; the original gzip
container has a separate hash. Compression reproduction is not the proof.

The audit imports no new primary constructor, cover search or exact-sign code.
It reconstructs source geometry and polynomials, checks every cover and dual,
then rechecks each complete curve and actual rational ratio. Accepted source/
cone/gate/pi arithmetic and written theory remain shared dependencies. These
checks are not a formal proof checker or independent validation of ideal physics.

No calibrated uncertainty, specimen identity, material/RPM intervention, physical
service scaling, practical propeller loss, native map admission, aircraft or
hardware qualification, source-rights resolution or operating authority follows.
Earlier protocols, failures, capacity decisions and unconstrained unit suprema
remain immutable and retain their original scopes.
