# A torsion rod with root spring and rotational inertia

This is a conservative stationary extension of the
[massless-root study](../root-compliance-v1/reference.md). With D=GJ,
rod polar mass per lengthm=rho*Ip,spanL,root springK>0 and concentrated root
rotational inertiaJr>=0,the energies are

```
V = (integral(D*theta_x^2 dx)+K*theta(0)^2)/2
T = (integral(m*theta_t^2 dx)+Jr*theta_t(0)^2)/2.
```

Variation gives D*theta_xx=m*theta_tt,
D*theta_x(0)=K*theta(0)+Jr*theta_tt(0),andtheta_x(L)=0.
For phi(x)=cos(beta*(1-x/L)),kappa=K*L/D,mu=Jr/(m*L):

```
omega^2 = D/(m*L^2)*beta^2
beta*tan(beta)+mu*beta^2-kappa = 0.
```

Definitions and equation41of [this published torsion-bar analysis](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105),
read2026-11-19,have the corresponding free-end spring/inertia dependence after
reflecting the coordinate. We derive the boundary from the energies above;
no paper table,measurement or fitted parameter is imported.

## Ordered roots,modal mass and finite elements

For beta>0 away from tangent poles,the derivative is
(beta+sin(beta)*cos(beta))/cos(beta)^2+2*mu*beta.
It is positive on(0,pi/2),and on every later branch becausebeta>pi/2>1/2.
The residual goes from negative to positive on(0,pi/2)and between each later
pair of poles. Thus one root lies in each registered interval. A tangent pole
is not a root of the entire characteristic equation.
Higher roots can lie below n*pi;using the old massless half-interval can miss
them. Positive energies give a self-adjoint generalized eigenproblem with
positive frequencies,not a spinning-rotor stability result.

For this unnormalized mode,the rod modal mass shape is
Mrod=1/2+sin(2*beta)/(4*beta). The root fraction of generalized kinetic energy
is mu*cos(beta)^2/(Mrod+mu*cos(beta)^2). This is modal participation in the
authored conservative system,not a measured attachment mass or damping ratio.

Linear torsion elements use stiffnessn*[[1,-1],[-1,1]]and consistent mass
[[2,1],[1,2]]/(6n). Assemble the rod,addkappa toK00andmu toM00.
Forlambda=beta^2,the tridiagonalK-lambdaM has nonzero negative off-diagonals.
Leading determinant signs,with isolated zeros skipped,count its negative
eigenvalues. SinceM is positive definite,this is the number of generalized
eigenvalues belowlambda. Independent rational LDL uses a2x2pivot when an
exact1x1pivot vanishes;that block has one negative and one positive eigenvalue.
Neither proof uses a perturbed zero pivot. Float proposals alone are not gates.

Nested conforming FE spaces give variational upper approximations,including
the root mass in the denominator. Certified eigenvalue brackets and the
analytic continuum brackets supply the registered finest-gap check. These
gates qualify the1Dsystem,not continuum accuracy of a physical propeller.

## Static/frequency readouts and a local ambiguity construction

Static tip compliance remains Ctip=L/D+1/K. Define
S=omega1^2*Ctip*m*L=beta1^2*(1+1/kappa).
The earlier massless model has S in(1,pi^2/4),monotonically increasing with
its first root. A new S outside that range is incompatible with that
counterfactual model;it must not acquire an invented material estimate.
If admitted,its massless inversion may give a biased G despite an exact
static/frequency pair. Known rod inertia alone does not identify an unknown
attached root inertia.

More directly,foralpha>1 choose

```
kappa_a = alpha*kappa
z = D_a/D = (1+1/kappa_a)/(1+1/kappa)
beta_a = beta1/sqrt(z)
mu_a = (kappa_a-beta_a*tan(beta_a))/beta_a^2.
```

When mu_a>0 and0<beta_a<pi/2,the alternative has
K_a/K=alpha*z,Jr_a/(mL)=mu_a,identical Ctip,and identical omega1.
We retain two nearby support-ratio perturbations per forward case to demonstrate
local nonuniqueness,not a maximum uncertainty range. Each alternative's
parameters are correlated functions of the same exact beta1;not every point
of their separate interval enclosures is an equal-readout solution.

The isotropic diagnostic holds the source E independently fixed and computes
nu_a=(1+nu_source)/z-1 for each of the three inherited authored nu values.
An in-domain value is only algebraic compatibility with(-1,1/2),not a qualified
material card. If D,E,root inertia or other quantities are independently
known,the admissible ambiguity can shrink;this study does not ignore such
future measurements or claim that every parameter is unidentifiable forever.

As a worked identity,for kappa=1 andalpha=101/100,z=201/202. The alternative
rigidity changes while(alpha*z)changes root stiffness,and z*beta_a^2=beta1^2
preserves frequency. Positive mu_a and first-branch membership are checked
for each registered case rather than assumed from a rounded midpoint.

## Arithmetic and scope

The primary reuses the pinned Decimal60directed kernel and Machin/Taylor
bounds,with explicit integer-pi argument reduction for higher modes. Exact
integer FE sign counts audit every proposed bracket. Decimal110and a separately
assembled rational block-LDLimplementation check the same written model.
This is not a proof assistant,empirical confidence interval or measured modal
identification. Generated readouts are exposed sensitivities.

All old root-compliance,section,energy,spinning and failed/corrective studies
remain unchanged. Root damping,warping,spin,centrifugal/flap/lag/gyroscopic
coupling,attachment stress,material/fixture metrology and aircraft validity
remain open. No physical operation or material qualification follows.
