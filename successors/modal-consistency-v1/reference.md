# Exact nonlinear image of three stationary readouts

Use the unchanged [root-inertia model](../root-inertia-v1/reference.md) and
[fixed-pair uniqueness proof](../two-mode-inference-v1/reference.md).
The new question is existence for finite readout changes, not another local
Jacobian rank check. All source mode outputs are already exposed model values.

With known span L, torsion constant J and rod polar mass mL, let D=GJ>0,
K>0 and mu=Jroot/(mL)>=0. Static compliance C=L/D+1/K and ordered modes obey

```
k=K*L/D,
beta*tan(beta)+mu*beta^2-k=0,
omega_i^2=D*beta_i^2/(m*L^2).
```

The first beta is in (0,pi/2), the second in (pi/2,3pi/2). The
[Bushra, Anwar and Asifa article](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105),
equation 41, supplies the spring/inertia torsional-bar context after reflecting
the coordinate. Its abstract, governing equation and equation 41 were inspected.
No article coefficient, observation or claimed inverse theorem is imported.
The following image argument is derived here for the stated conservative model.

## Necessary and sufficient readout domain

Define dimensionless signatures S=omega1^2*C*mL and T=omega2^2*C*mL,
and alpha=pi^2/4. A physical triple exists exactly when

```
0 < S < alpha < T,
and either S <= 1, or T <= T0(S).
```

For 1<S<alpha, define the unique b in (0,pi/2) satisfying

```
sigma(b)=b^2+b*cot(b)=S,
k0=b*tan(b),
b2*tan(b2)=k0, b2 in (pi,3pi/2),
T0(S)=(1+1/k0)*b2^2.
```

Equality T=T0 admits mu=0. Equality T=alpha is an unattained infinite-parameter
limit, not a finite admissible triple. This is an exact-model existence domain;
it does not identify the parameters of a physical specimen.

First, sigma increases strictly from 1 to alpha. Its derivative is

```
sigma'(b)=[sin(2b)/2-b*cos(2b)]/sin(b)^2.
```

The numerator starts at zero and has derivative 2b*sin(2b)>0 on (0,pi/2).
Thus the massless source boundary k0(S) is unique whenever 1<S<alpha.

For fixed C and omega1, the earlier family is

```
lambda1(k)=S*k/(k+1),
D(k)=(L/C)*(1+1/k), K(k)=k*D(k)/L,
mu(k)=[k-sqrt(lambda1)*tan(sqrt(lambda1))]/lambda1.
```

Nonnegative mu requires S<alpha. For 0<S<=1, the first-branch inequality
sigma(b)>1>=S makes mu(k)>0 at every k>0; at S=1 the zero-inertia value
is only approached as k tends to zero. For 1<S<alpha, the connected physical
family begins at k0(S), with mu=0, and continues to infinity. This also follows
from the earlier positive mu derivative on the physical set.

The earlier fixed-pair derivative proves that the correctly labelled second
frequency, and therefore T(k), decreases strictly along this family. As k tends
to infinity, beta1 tends to sqrt(S)<pi/2 and mu/k tends to 1/S. At every fixed
beta in (pi/2,3pi/2), away from the poles, the characteristic residual has
leading term k*(beta^2/S-1)>0. The second root consequently approaches pi/2
from above. Hence T(k) tends to alpha from above.

For S<=1 the lower endpoint is k->0, where beta2 stays above pi/2 while
(1+1/k) diverges, so T tends to infinity. For S>1 the lower endpoint is k0,
and T reaches T0(S). Continuity and strict decrease therefore prove both
necessity and sufficiency of the domain stated above. The earlier uniqueness
argument then proves exactly one physical triple for each admitted readout.
No monotonicity of T0 as a function of S is assumed.

## Finite readout boxes and what their outcomes mean

Use coordinates (C,omega1^2,omega2^2), each multiplied independently by a factor
in [1/r,r], for r=1.0001 or1.000001. These are newly authored finite boxes;
they are not finite interpretations of the previous differential-log
(C,omega1,omega2) errors. Relative squared-frequency error differs from relative
frequency error. No sensor covariance or physical error coverage is supplied.

Two corners per box have Cfactor*omega_i_squared_factor=1 for both modes.
They preserve S,T exactly: D and K scale by1/Cfactor, while k and mu stay
unchanged. Parent existence supplies exact correlated controls without rounding
a massless boundary into a negative inertia. Other corners use the full
nonlinear image inequalities and retain unresolved numerical boundaries.

Every box contains the original physical source center, so every box has some
compatible readings. An incompatible corner proves that not every reading in
that box is compatible; it does not prove an empty parameter inverse set.
Admitting all eight corners alone does not establish the same for the interior
of this curved image. We optionally enclose the box by

```
S in [S_source_lower/r^2,S_source_upper*r^2],
T in [T_source_lower/r^2,T_source_upper*r^2].
```

If the image inequalities hold throughout that enclosing rectangle, every
actual finite reading in the box is admitted. Otherwise the interior remains
unqualified by this sufficient test. No complete nonlinear parameter bounds,
confidence intervals or constrained least-squares fit are produced.

For S intervals above1, sigma inversion bounds k0 from below and above.
The massless second root increases with k0, so Cartesian multiplication
encloses T0=(1+1/k0)*beta2^2 without assuming T0(S) itself is monotone.
For an S interval crossing1, the S<=1 portion has no finite upper bound;
the S>1 portion has T0 at least (1+1/k0_upper)*pi^2. This lower bound can
certify the whole rectangle even though no finite upper boundary is available.
Loss of such a conservative certificate is not a proof of interior failure.

## Numerical certificates and independence

The primary reuses the pinned Decimal60 directed interval arithmetic and
bounded Taylor/Machin helper. It does not import a parent scientific solver.
New sigma and massless-second-mode bisections retain strict endpoint signs;
if a midpoint cannot be signed for an interval target, the already certified
bracket is retained. A target width is a stopping request, not a claim that
source root enclosures can be refined by pretending they are exact points.

The independent Decimal160 implementation imports neither the primary image,
numeric module nor old interval kernel. It verifies 70 parent mode brackets,
all signature and second-root endpoints, all Cartesian T bounds, each finite
readout enclosure and status, and every exact scale identity. Numerical root
enclosures are not physical uncertainty. Written continuum proofs, the source
model and source IO are shared; no formal proof-assistant build or separate
scientific assessor is claimed.

Known geometry/mass, correct mode labels, linear stationary torsion and the
ideal root attachment remain assumptions. Spin, aeroelasticity, damping,
warping, strength/fatigue, fixture identification and material metrology are
outside the model. Earlier 70 equal-two-readout aliases, linear negative-inertia
steps, failed studies and all source spectra remain unchanged. Independent
physical observations and model-discrepancy analysis are still required.
