# An exact unit supremum without a maximizing propeller curve

This successor retains the [parent class](../anchored-curves-v1/reference.md):
fixed printed positive advance-ratio support, coefficient printing/error boxes,
authored Lipschitz caps, ideal axial-disk power everywhere and globally strictly
positive continuous CP. It targets only the 21 accepted unit-upper queries.
All are unrestricted LIPSCHITZ; no new theorem is applied to the monotone class.
The six source sweeps and 106 signed rows are already exposed, not new samples.

Write the nonnegative ideal load as

    F(y,z) = z*(y+sqrt(y²+8z/pi))/2, y>0,z>=0.

The elementary properties used below are: F is nondecreasing in z,
0<=partial F/partial y<=z, and

    F(x,t)<=x*t+2*t²/(pi*x)<=x*t+t²/x.

The first inequality follows from sqrt(x²+u)<=x+u/(2x); the second uses pi>2.
These are statements of the stated ideal functional, not empirical propeller
loss bounds. Accepted source/cone proofs and separate pi arithmetic are reused.

## A continuous family certificate

Use the parent's first RELAXATION_DUAL anchor x. Require the source envelope
margins Tlo(x)<=0<Thi(x), Plo(x)<=0<Phi(x), and positive support and L. Set

    K=1/x,
    tmax=min(1,Thi(x),L,Phi(x)/(x+K))/2,
    p(t)=x*t+K*t²,
    Tt(y)=max(Tlo(y),t-L*abs(y-x)),
    Pt(y)=min(Phi(y),p(t)+L*abs(y-x)).

For every 0<t<=tmax the anchor lies inside its source intervals, and the accepted
anchored-cone theorem supplies complete source-admitted Lipschitz curves with
those anchor values. In particular, t<=1 and p(t)<Phi(x). Check two complete
gate inequalities: the closed zero-limit pair at t=p=0, and the positive top
pair at t=tmax. A failure retains an unresolved status; it does not change x
or the source class. The zero-limit pair is never counted as an admitted
strict-positive-power witness.

Let r=abs(y-x). The zero pair's thrust is max(Tlo(y),-L*r), so its ideal load is
exactly F(y,max(Tlo(y),0)). Its power is at most L*r. The zero check therefore
proves F(y,max(Tlo(y),0))<=L*r for the full support.

For any positive t<=tmax, Tt<=Ttmax. The top check proves
F(y,max(Tt(y),0))<=Phi(y). For z=max(t-L*r,0), monotonicity in z and the derivative
bound in y give

    F(y,z)<=F(x,t)+t*r<=p(t)+L*r,

because t<=L. The Tlo branch is also below p(t)+L*r by the zero check. Taking
the maximum of the two thrust branches and then the minimum of the two power
upper bounds proves F(y,max(Tt(y),0))<=Pt(y) for every y and every positive t
in the entire stated interval. Finite samples are not the proof of this
continuum statement. The sufficient inequalities and written argument are.

The top curve has strictly positive power everywhere, hence Phi does too.
For every positive t, p(t)+L*r>=p(t)>0. Compactness and continuity therefore give
a strictly positive minimum of Pt on the full support. The class permits that
minimum to approach zero across different curves; it does not impose one
positive floor common to all curves.

## Supremum and nonattainment

The actual efficiency at the anchor is

    eta(t)=x*t/p(t)=x²/(x²+t),
    0<1-eta(t)=t/(x²+t)<t/x².

For any requested gap 0<delta<1, choose the positive
t=min(tmax,delta*x²/2). This constructs a full admitted curve with anchor
efficiency greater than 1-delta. Together with the universal ideal upper bound,
the whole-function class therefore has exact peak-efficiency supremum 1.

No single admitted curve attains it. At positive thrust F(y,T)>y*T strictly,
and CP>=F; at nonpositive thrust y*T/CP<=0. Thus each point has efficiency
strictly below 1. An individual curve has continuous efficiency on compact
positive-J support because its CP is globally strictly positive. Its maximum
is attained and remains strictly below 1. The limiting zero-power anchor is
outside the admitted class. The supremum is not an exactly unit maximizer.

## Execution and limits

The [protocol](protocol.json) selects the same 432 parent queries and preserves
their enclosures verbatim. It targets 21 unit ceilings while retaining 317
incompatible and 94 strict-subunit results. Those 94 exact optima are not solved
by this theorem. At each certified target, five finite positive-load witnesses
at exponents 0,4,16,32,64 supplement the continuum argument and are fully checked.

The new audit imports no primary constructor or optimizer. It uses accepted
separate source-envelope geometry and Bernstein arithmetic to recheck all
zero/top/sample cells, continuity, source bounds, anchors and strict positivity,
and exact rational inequalities to check the continuous family parameters.
Source/cone proofs, legacy arithmetic and written theory remain shared;
this is not a formal proof checker or independent validation of ideal physics.

No metrology, physical loss model, efficiency observation, material/RPM effect,
native component map, aircraft feasibility, hardware qualification, source
rights resolution or operating authority follows. Approaching 1 while useful
thrust and power vanish is not a finite-service performance claim. Earlier
protocols, outcomes, failures and physical evidence gaps remain unchanged.
