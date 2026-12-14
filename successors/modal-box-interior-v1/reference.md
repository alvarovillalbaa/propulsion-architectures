# Whole boxes, a critical modal ratio and why corners can fail

The [parent exact image](../modal-consistency-v1/reference.md) uses
S=omega1^2*C*mL,T=omega2^2*C*mL and alpha=pi^2/4. Its existence conditions
are 0<S<alpha<T, plus T<=T0(S) when S>1. Its five unqualified interiors
used independent S/T rectangles that discarded the common compliance factor.
We retain the original physical model and improve that certificate here.

All source data and prior corner outcomes are exposed. This is a successor
derivation, not a correction to the earlier conservative result or a new
physical experiment. The earlier [spring/inertia source context](../modal-consistency-v1/source-review.json)
is unchanged. The associated [article's equation 41](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105)
was reopened; it is model context, not a source for the following box theorem.

## A single critical point on the massless boundary

For the massless model beta_i*tan(beta_i)=k, let lambda_i=beta_i^2 and
B0=k(k+1). Implicit differentiation gives

```
lambda_i' = 2*lambda_i/(B0+lambda_i),
d ln(lambda2/lambda1)/dk
 = -2*(lambda2-lambda1)/[(B0+lambda1)*(B0+lambda2)] < 0.
```

Thus R0(k)=lambda2/lambda1 decreases strictly from infinity to9 as k runs
from zero to infinity. The upper readout boundary can also be written
B(k)=(1+1/k)*lambda2(k). Its derivative is

```
B'(k) = lambda2/k^2 * (B0-lambda2)/(B0+lambda2).
```

The equation H(k)=B0-lambda2=0 has one solution. For k<=1/2,
B0<=3/4<lambda2 because beta2>pi. For k>1/2,
H'=2k+1-2lambda2/(B0+lambda2)>2k-1>0. H tends to infinity at large k.
So B decreases to a unique strict minimum and then increases. Call its
support, frequency ratio and second signature k*,R*,T*.

The critical second root satisfies

```
beta*tan(beta) = (sqrt(1+4beta^2)-1)/2,
pi < beta < 5pi/4.
```

The residual derivative is tan(beta)+beta*sec(beta)^2 minus
2beta/sqrt(1+4beta^2), which is greater than pi-1>0 on this branch.
Endpoint signs therefore isolate exactly one root. Defining k* by the square
root makes k*(k*+1)=beta^2 an exact correlated identity. Its first massless
mode then determines R*,S*,T*. These are dimensionless constants of this ideal
model, not material measurements or physical sensor specifications.

## Necessary and sufficient box criterion

Choose any fixed reference squared frequency and normalize

```
p=omega1^2/omega_ref^2, q=omega2^2/omega_ref^2,
c=mL*C*omega_ref^2,
S=c*p, T=c*q, R=q/p.
```

Consider a positive independent rectangular box in (c,p,q), with all corners
admitted by the exact image. The first-signature ceiling and second-signature
floor then hold everywhere: their extrema are coordinate corners. In
particular, all frequencies remain correctly ordered. Only the nonnegative-
root-inertia upper bound needs further attention.

For R>9, the massless ratio determines a unique k(R). The largest allowed c
is U(p,q)=B(k(R))/q, with equality admitting zero inertia. For 1<R<=9,
the relevant upper boundary is the first-mode ceiling U=alpha/p, where equality
is excluded by the already checked spectral gate. The two formulas join
continuously at R=9.

For fixed p, increasing q increases R, decreases k and decreases the massless
first signature. Hence U is nonincreasing in q; the q_high face is worst.
On that face p=q_high/R0(k) increases strictly with k. The only possible
interior minimum of U as p varies occurs at k*, or R=R*. At R=9 the
massless branch changes from increasing U to the decreasing alpha/p branch:
that transition is a local maximum and adds no minimum to check.

Consequently, admitted corners certify every readout in the box if R* is
outside the q_high-face ratio interval. If R* lies inside, the additional
necessary and sufficient test is

```
c_high*q_high <= T*.
```

If it fails, p*=q_high/R* is an attained incompatible reading, even though
the corners can all be admitted. The closed massless inequality and open
spectral gates remain distinct. Numerical overlap at a boundary is retained;
the software does not decide an equality by clipping an interval.

For the unchanged source reciprocal factor r, the q_high-face ratio endpoints
are Rsource and Rsource*r^2, and c_high*q_high=Tsource*r^2. This preserves the
same compliance multiplier in both signatures, without assuming an independently
measured covariance model. Every source box still contains its source center;
an incompatible corner or interior point never implies an empty inverse set.

## An actual authored counterexample to corners alone

Use the exposed massless source cases k=1 and k=10. The critical support lies
strictly between them, so R0(1)>R*>R0(10), while both B(1),B(10)>T*.
The preregistered dyadic construction chooses Ttest strictly between the upper
T* enclosure and the smaller lower B endpoint enclosure.

Set q=1,c=Ttest and vary p over [1/R0(1),1/R0(10)]. At each endpoint,
Ttest is below the corresponding maximum allowed c, so both readouts are
physical. The interior p=1/R* violates the upper bound because Ttest>T*.
The first-signature ceiling and second-signature floor remain satisfied.
This is a genuine one-dimensional normalized readout box with physical
endpoints and an incompatible interior, not merely a fake parent flag.

It is an authored model example, not one of the70source boxes or an independent
physical observation. Its critical constants and development controls are
exposed before the complete successor matrix. No blind-validation claim follows.

## Proof boundaries and preservation

The primary reuses the pinned directed Decimal60 arithmetic helper. A separate
Decimal180 implementation refines both new roots and checks critical enclosures,
all70decisions and the counterexample. Both paths explicitly reuse the unchanged
parent independent auditor for its560corner/182boundary premises. That legacy
verification and the written continuum proof are shared; the new audit is
independent only for the new numerical work. No proof assistant or additional
scientific assessor is claimed.

All parent spectra, finite readouts, perturbation sizes and first outcomes stay
unchanged. The five formerly unqualified interiors remain unqualified in the
frozen parent; any stronger result belongs to this successor. No full parameter
inverse set, probability coverage, physical G/K/Jroot, geometry/mass calibration,
spinning rotor, aeroelasticity, strength/fatigue qualification or operating
authority is supplied. Physical observations and metrology remain separate gates.
