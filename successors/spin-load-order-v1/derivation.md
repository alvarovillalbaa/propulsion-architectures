# Convex influence and speed order for a tensile rotating cantilever

This original derivation extends the existing static straight radial beam
operator. It is a written mathematical proof, without a formal proof checker or
physical validation. The [centrifugal parent](../centrifugal-stiffening-v1/reference.md)
owns its mechanics sources and exclusions. The [load-shape parent](../load-shape-bounds-v1/derivation.md)
owns the finite-cap feasibility and convex-secant extremizer argument.

Let EI(x)>0 be piecewise constant on [0,L]. Let N(x)>=0 be continuous and
piecewise continuously differentiable. Clamped-root/free-tip equilibrium is
defined weakly by integral EI*y''*v''+N*y'*v'=integral q*v, with fixed dead q>=0.
The coercive bending term gives uniqueness. Setting z=y', using v(x)=integral_0^x
phi and reversing the load integral, yields the second-order problem

```text
-(EI z')' + N z = S(x), S(x)=integral_x^L q(s) ds >= 0
z(0)=0, (EI z')(L)=0; y(x)=integral_0^x z.
```

Across section steps z and EI*z' are continuous. No changing load direction,
geometric nonlinearity, twist or aerodynamic feedback is introduced.

## Positive inverse and pointwise speed order

For -(EI z')'+N z=f>=0, test the weak equation with z_-=max(-z,0). Its left
side is -integral [EI*(z_-')^2+N*z_-^2], while the right side is nonnegative.
Thus z>=0. The one-dimensional positive Green function gives strict positivity
away from the clamped endpoint when f is nonzero and nonnegative.

For N2>=N1>=0 and the same q, let z1,z2 be their slopes. Then

```text
[-(EI d/dx)' + N2] (z1-z2) = (N2-N1) z1 >= 0.
```

The difference has homogeneous mixed boundary conditions, so z1>=z2 at every
x; integrating gives y1>=y2 at every x. Because z1-z2 is zero at the clamp and
nonnegative immediately to its right, its right derivative is nonnegative.
The root elastic bending moment EI(0)z'(0) therefore also decreases. This uses
only ordered nonnegative N; it does not require N to decrease along the span.
It does not order interior curvature, axial stress, combined nominal stress,
allowables or fatigue. Centrifugal axial stress can increase while flap response
decreases.

## Convex tip influence requires nonincreasing tension

Let w be the unit-tip-force influence and u=w'. It obeys

```text
-(EI u')' + N u = 1; u(0)=0, (EI u')(L)=0.
y(L)=integral w(s) q(s) ds.
```

The unit tip force defines an adjoint influence, not an admitted ordinary-density
load witness. The positive inverse gives u>0 for x>0. Set m=EI*u'. Then

```text
m'=N*u-1; m(L)=0; m'(0)=-1
-m''+(N/EI)m=-N'*u.
```

If N'<=0 almost everywhere, the right side is nonnegative. The root condition
in the weak equation is a positive unit boundary flux: integral m'*phi'+
(N/EI)m*phi=integral(-N'*u)*phi+phi(0), with phi(L)=0. Testing with m_- proves
m>=0. Strict positivity on [0,L) follows from the positive mixed Green kernel
and nonzero root flux. One elementary construction uses the positive terminal
solution t''=(N/EI)t, t(L)=0,t'(L)=-1: its reversed Volterra equation has positive
kernel and t>0 before L; its contribution from the root flux is strictly positive.
Nonnegative interior forcing adds a nonnegative contribution.

Consequently w''=m/EI>0 on every open section before L. Flux continuity makes
w' continuous at steps; hence w is strictly convex on the whole span. The
central-band minimum and outer-band maximum at a finite cap are therefore
**unchanged as load shapes**. Uncapped infimum/supremum still use the relaxed
central/end atoms and are not attained by nonzero ordinary densities. Their
numerical values now involve w for the rotating operator; this stage does not
evaluate those new optimal endpoint values.

For radial centrifugal prestress,
N(x)=Omega^2*integral_x^L rho(s)A(s)(r0+s)ds. Positive mass, r0>=0 and fixed
geometry give N>=0, N'=-Omega^2*rho*A*(r0+x)<=0, continuity and N(L)=0. Thus the
theorem applies at every finite real Omega, including zero. Order is by Omega^2,
not signed angular speed. A fixed nonnegative body load stays fixed across
candidate aerodynamic shapes; its response changes with spin and adds the same
offset to all candidates at one spin.

## Exact counterexample for nonnegative tension alone

On unit span with EI=1, set

```text
D(s)=4-5s+2s^2 >= 1
N(s)=12/D(s)>0; N'(s)=12*(5-4s)/D(s)^2>0
u(s)=s*D(s)/10
u''-N*u=-1; u(0)=0,u'(1)=0
w(s)=s^2/5-s^3/6+s^4/20
w''(s)=(1-s)*(2-3s)/5<0 for 2/3<s<1.
```

At cap12, force1 and first moment5/6, compare density12 on the central band
[19/24,7/8] with density12 on [35/48,37/48] union [43/48,45/48]. Both are ordinary
integrable densities, with identical force, moment and cap. The split bands have
strictly smaller integral w*q. Thus the central band need not minimize when
tension increases. This is not a counterexample to centrifugal tension, whose
spanwise derivative has the opposite sign.

## Numerical evidence boundary

Eight old authored spanwise cases receive exact quadratic centrifugal-coefficient
checks, retaining three original outside-domain labels. All 40 old cap/load-class
statuses remain, with theorem transport rather than new spinning endpoint scores.
Six existing continuum references supply interval comparisons at 65 stored
nodes, three speed pairs and two quantities, plus six root-moment comparisons.
These 786 stored consequences illustrate the continuous theorem; sampled signs
are not its proof, and old intervals are not new independent measurements or
continuum solves. The parent's finite pi token remains its numerical-model
definition. No material, aerodynamic cap, actual rotor response or aircraft
qualification is inferred.
