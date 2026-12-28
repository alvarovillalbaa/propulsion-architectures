# Two stationary modes: uniqueness and readout conditioning

The [parent model](../root-inertia-v1/reference.md) retains a uniform stationary
Saint-Venant rod with known span L, torsion constant J and polar rod mass mL.
D=GJ is rigidity, K>0 is root spring stiffness and mu=Jroot/(mL)>=0. Its exact
static compliance is C=L/D+1/K, and its simple ordered frequencies obey

```
omega_i² = D*beta_i²/(m*L²)
F(beta_i) = beta_i*tan(beta_i)+mu*beta_i²-kappa = 0
kappa = K*L/D.
```

[Bushra, Anwar and Asifa (2025), equation 41](https://www.acadlore.com/article/ATAMS/2025_3_1/atams030105)
provides the parent spring/inertia torsion-bar context after reflecting the
coordinate. No article measurement or coefficient enters this successor.
The inverse argument below is derived here for the stated conservative model;
the source is not cited as proving it. The already generated first two modes
of all 35 parent cases are exposed inputs, not new experimental readouts.

## Jacobian without tangent-pole cancellation

Use parameter coordinates p=(ln D,ln K,mu) and readout coordinates
y=(ln C,ln omega_1,ln omega_2). These are differential coordinates, not finite
percentage changes. Put k=kappa, lambda_i=beta_i² and
`B_i=k+(1+mu)*lambda_i+(k-mu*lambda_i)²`.
Implicit differentiation gives B_i=beta_i*F_beta(beta_i)>0. The Jacobian is

```
J = [ -k/(k+1)       -1/(k+1)       0           ]
    [ 1/2-k/B_1      k/B_1          -lambda_1/B_1 ]
    [ 1/2-k/B_2      k/B_2          -lambda_2/B_2 ].
```

This formula absorbs the characteristic equation algebraically rather than
subtracting large tangent terms near a pole. Expanding its determinant yields

```
det J = (lambda_2-lambda_1)*[k(k+1)+mu²*lambda_1*lambda_2]
        / [2(k+1)*B_1*B_2] > 0.
```

Simple, correctly labelled modes have lambda_2>lambda_1>0. Thus every positive
k and nonnegative mu has full local rank. At mu=0, the physical domain is
one-sided; a symmetric unconstrained linear error box can still cross mu<0.
Rank does not turn such steps into physical alternatives.

## Conditional uniqueness beyond a local rank test

Fix compatible exact C and omega_1 and write S=omega_1²*C*mL. The parent
massless upper signature bound and the nonnegative-inertia frequency reduction
imply 0<S<pi²/4. All possible triples matching this pair lie on

```
lambda_1(k) = S*k/(k+1)
D(k) = (L/C)*(1+1/k),  K(k) = k*D(k)/L
mu(k) = [k-beta_1*tan(beta_1)]/lambda_1,  k>0.
```

The first beta stays in (0,pi/2) for all k>0. Let q=beta_1*tan(beta_1).
On the physical part mu>=0, k>=q and q>lambda_1 since tan(beta)>beta.
With B0=k(k+1), differentiation gives

```
mu'(k) = (2B0-B_1)/(2B0*lambda_1) > 0
2B0-B_1 = 2k²-lambda_1+q-q²
          >= q²+q-lambda_1 > 0.
```

The continuous function mu(k) tends to positive infinity as k grows, since
beta_1 tends to sqrt(S)<pi/2. At every physical point, including a zero,
mu'>0. Consequently a physical component cannot end by crossing downward
through zero; the admissible set is one connected upper interval, with its
possible finite zero endpoint included. This rules out disjoint physical
branches missed by a local derivative argument.

The correctly labelled second root is simple and smooth on that interval.
Along the same fixed pair,

```
d ln(omega_2)/dk =
 -(lambda_2-lambda_1)*[B0+mu²*lambda_1*lambda_2]
 / [2B0*lambda_1*B_2] < 0.
```

Hence exact C,omega_1,omega_2 have at most one physical triple in this model.
Compatible generated readouts have their source triple as an existence witness.
No existence or consistency claim is made for arbitrary noisy readouts. Unknown
geometry, rod mass, mode labels, extra attachment physics or instrument scales
change this inference problem. No physical G,K,Jroot is estimated here.

## Complete linear boxes and their limitations

For each case, bound the inverse Jacobian with exact rational interval arithmetic
on a 2^-160 lattice, consuming the pinned parent beta brackets. Check both
matrix inverse identities and the positive determinant/family derivative signs.
For each of two authored independent differential-log readout boxes, retain all
eight vertices. For a fixed exact inverse matrix, the sharp coordinate radius is
`r_i=sum_j |Jinverse_ij|*epsilon_j`; interval radii enclose that linear quantity.
They do not enclose a finite nonlinear inverse or include model discrepancy.

The diagnostic compares max(r_lnD,r_lnK,r_mu/(1+mu)) with 0.01. Its labels
describe only an authored step-size screen; a small radius does not prove a
linear truncation bound or physical coverage. Keep every negative-mu step and
every unresolved sign; do not clip them or fit a constrained parameter estimate.

As an exact scaling control, D and K multiplied by s keep k and mu unchanged,
send C to C/s and both frequencies to sqrt(s) times their old values. Therefore
`J*[2,2,0]=[-2,1,1]` and its inverse identity hold. This chosen correlated
direction is a control, not an assumed sensor covariance or a claim that
independent calibration errors cancel.

The audit imports neither primary model, intervals nor study. It refines each
parent bracket with independent Decimal120 Taylor trigonometry, differentiates
the implicit F directly and uses Gauss-Jordan inversion. Separate exact rational
point algebra checks the polynomial determinant and two-equation elimination.
Numerical agreement checks implementations, not the global continuum proof or
physical applicability. Written reasoning, parent mode brackets and IO are
shared; no proof assistant or independent scientific assessor is claimed.

All parent spectra, 70 equal-two-readout alternatives, finite-element outcomes,
massless counterfactual refusals and native studies remain unchanged. Stationary
torsion with ideal known geometry is not a spinning blade, aeroelastic rotor,
strength/fatigue model or material calibration experiment. Independent fixture,
geometry, mass, mode and sensor characterization, nonlinear noise consistency
and physical observations remain required for those applications.
