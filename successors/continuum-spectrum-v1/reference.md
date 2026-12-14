# A vector continuum certificate instead of a matrix-only contrast

Both operators already exist in the pinned source lineage. This successor
changes their verification,not their physics,static states,material inputs
or exposed cases. Write the dimensionless fields as y=(v,phi),with the source
mass normalization and inner product integral(v²+phi²). The operator is

```
L y = -(B y')' + W y,
B = [[chi,chi*h],[chi*h,1+C]], W=diag(-gamma,V),
h=sqrt(d)*q, C=chi*n+(3b+chi*d)*q², V=eta*cos(2theta).
```

For displaced-radius feedback,gamma=chi*kappa and n,q,theta come from its
enclosed equilibrium. For reference dead load,gamma=0 and the original
prescribed tension and enclosed pitch are retained. The root condition is
y(0)=0 and the tip condition B(1)y'(1)=0. The source time scale gives
omega²=scale*lambda. The mass matrix in this Hilbert space is the identity.

## Operator domain and the neighbouring eigenvalue

The true static solutions satisfy smooth ODEs with a positive constitutive
tangent. Their coefficient matrices are smooth,uniformly positive definite
on the admitted domain. The symmetric root-Dirichlet/tip-natural form on a
finite interval therefore defines a self-adjoint,compact-resolvent operator.
The documented derivative bounds below concern these true coefficients,
not derivatives of their piecewise-linear saved approximations.

For a sine trial in either coordinate,

```
v=sum a_j sin(k_j*s), phi=sum t_j sin(k_j*s),
k_j=(2j+1)*pi/2.
```

Both fields vanish at the root and both derivatives vanish at the tip.
Thus the trial belongs to the operator domain,not merely its energy-form
domain. This point is needed for a finite L² differential residual. Its
norm N=sum(a_j²+t_j²)/2 is an exact rational number when saved decimal
coefficients are parsed as rationals.

Young's inequality gives the diagonal form lower bound

```
Energy >= chi/2*||v'||²-gamma*||v||²
          +(1-chi*d*Q²)*||phi'||²-eta_max*||phi||²,
Q=eta_max/2, or Q=0 for exact constant-angle states.
```

With M=1-chi*d*Q²>0,mixed-boundary min-max yields

```
lambda1 >= min(chi*pi²/8-gamma,M*pi²/4-eta_max),
lambda2 >= B2=min(chi*pi²/8-gamma,9*M*pi²/4-eta_max).
```

The second formula follows because at most the first torsion eigenvalue
of the diagonal comparison lies below that minimum. It uses a **lower**
bound for the second eigenvalue;an upper bound would not justify Temple.
The feedback axial expression is evaluated as chi*(pi²/8-kappa) to retain
that parameter dependence. Positivity and a strict Rayleigh upper<B2 gap
are checked for every proof.

## True static coefficient enclosures

The [feedback derivation](../centrifugal-feedback-v1.0.2/reference.md) supplies
uniform errors ew,et for the saved extension/pitch and its invariant
0<=w<=W. Its tension is

```
n(s)=kappa*integral_s^1(r+t+w(t))dt,
n'=-kappa*(r+s+w), n''=-kappa*(1+w').
```

The saved linear extension has an exactly integrable tail. An allowance
kappa*ew*(1-s) encloses the true tension. Nonnegative extension and the
certified root-tension upper are used as valid intersections. Because
0<=w'<=n(0),global bounds are
N1=kappa*(r+1+W),N2=kappa*(1+n_max). For reference load,n(s) is the exact
quadratic source law,N1=kappa*(r+1) and N2=kappa.

The saved sine-tail integral is evaluated with directed endpoint cosine
differences. Its allowance is eta_max*et*(1-s). A numerical cubic inverse
is only a guess;the inherited strongly-monotone constitutive residual
encloses q. Then

```
q'=[eta*sin(2theta)/2-chi*n'*q]/[1+chi*n+3b*q²].
```

At constant-angle or zero-spin states,q=q'=0 by exact model identities.
For global derivative bounds set

```
A1=chi*N1, A2=chi*N2,
T2=eta_max/2+A1*Q,
T3=eta_max*Q+A2*Q+2*A1*T2+6*b*Q*T2².
```

These enclose |q'| and |q''|. Hence

```
H0=sqrt(d)*Q, H1=sqrt(d)*T2, H2=sqrt(d)*T3,
C0=chi*n_max+(3b+chi*d)*Q²,
C1=chi*N1+2*(3b+chi*d)*Q*T2,
C2=chi*N2+2*(3b+chi*d)*(T2²+Q*T3),
V0=eta_max, V1=2*eta_max*Q,
V2=4*eta_max*Q²+2*eta_max*T2.
```

All products/divisions are outward interval operations. Shared J,chi,eta
and scale dependencies retain the source physical definitions;the boxes
are conservative enclosures,not newly fitted independent uncertainties.

## Rayleigh energy and vector residual

Let Aj=sum|a_i|*k_i^j and Tj=sum|t_i|*k_i^j. Integrate the constant
diagonal energy exactly:
sum[a_i²*(chi*k_i²-gamma)+t_i²*k_i²]/2. The remaining integrand is
F=2chi*h*v'*phi'+C*phi'²+V*phi². A bound for |F''| is

```
E2 = 2chi*[H2*A1*T1+2H1*(A2*T1+A1*T2)
           +H0*(A3*T1+2A2*T2+A1*T3)]
     +C2*T1²+4C1*T1*T2+2C0*(T2²+T1*T3)
     +V2*T0²+4V1*T0*T1+2V0*(T1²+T0*T2).
```

Here Aj,Tj mean trial derivative sums,not the static A1,T2 abbreviations
in the preceding subsection. The code keeps those quantities separate.
The m-cell midpoint allowance is E2/(24m²). The coefficient intervals
at each midpoint include the static-background error before summation.
Division by N gives an enclosure [Rlo,Rhi] for the true Rayleigh quotient.

For any exact rational anchor alpha,the residual components are

```
g_v=-chi*v''-chi*h*phi''-chi*h'*phi'-(gamma+alpha)*v,
g_phi=-phi''-chi*h*v''-chi*h'*v'-C*phi''-C'*phi'+(V-alpha)*phi.
```

The derivative bounds separate the exactly known diagonal oscillatory terms:

```
Gv=sum|a_i|*|chi*k_i²-gamma-alpha|*k_i
    +chi*(H0*T3+2H1*T2+H2*T1),
Gt=sum|t_i|*|k_i²-alpha|*k_i
    +chi*(H0*A3+2H1*A2+H2*A1)
    +C0*T3+2C1*T2+C2*T1+V0*T1+V1*T0.
```

On each cell,the full residual magnitude in a coordinate is at most its
midpoint interval absolute maximum plus G/(2m). Squared sums integrated
cellwise and divided by N give D>=||Ly-alpha*y||²/N. This covers the
whole-cell residual;it is not a sampled residual norm. The variance about
the true Rayleigh quotient is no larger than D for any anchor alpha.

The classical Temple inequality is stated for operator-domain trials in
[Grubisic,section1.2,equation1.3](https://arxiv.org/pdf/math/0511408),which was
inspected. The source paper's form-domain generalizations are not used here.
For completeness,the spectral decomposition gives
variance>=(R-lambda1)*(lambda2-R) when R<lambda2. Thus

```
max(coercivity_lower,Rlo-D/(B2-Rhi)) <= lambda1 <= Rhi.
```

This deliberately uses conservative interval endpoints,without assuming a
point Rayleigh value or a point trial eigenvector. Each of two resolutions
independently encloses the same continuous eigenvalue;their intersection
is valid. Conversion to Hz uses the source scale and directed pi bounds.

## Matched comparisons and controls

The reference and feedback operators use their own admitted static backgrounds
and full12-per-field source trials. No new equilibrium or finite eigenvector
is fitted. The ratio is enclosed from the two continuous lambda intervals;
the common source time scale cancels. At zero spin,chi>1 makes the first
mode torsional with exact lambda1=pi²/4 in both models. That continuum
identity gives exact ratio1 without claiming equal finite serialization.

Independent point flux shooting solves

```
phi'=(p_phi-h*p_v)/k, v'=p_v/chi-h*phi',
p_v'=(-gamma-lambda)*v, p_phi'=(V-lambda)*phi.
```

Two root-zero/unit-flux columns propagate by floating RK4. A fixed bracket
near the exposed source estimate locates a zero of the tip-flux determinant.
Bracketed cubic inversion and Gauss sine-tail integration reconstruct the
point coefficients separately. Two RK4 resolutions check that numerical
root against the continuum enclosure with a separately declared control
tolerance. Those nominal interpolated-background roots are controls,not
certified point values or evidence of physical model accuracy.

The derivation,shared directed arithmetic,section and source static proofs
remain trusted. Fresh proof reconstruction and exact scalar readback are
not an independent formal checker. No new observation,fit,holdout,material
identification,qualified strength/fatigue,forced amplitude,damping,full
rotor coupling or flight/control authority follows. Failed source versions
and the27/9 authored static screens keep their prior meanings. AE-05 receives
no new stress-history or fatigue calibration.

