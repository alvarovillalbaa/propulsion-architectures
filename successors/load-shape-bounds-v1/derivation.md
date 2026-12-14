# Sharp bounds at fixed force and root moment

This is an original derivation for the already declared unprestressed linear
Euler–Bernoulli operator. It adds no physical constitutive or aerodynamic law.
The [parent model](../spanwise-blade-v1/README.md) owns its mechanics references,
geometry, partial material interpretation and exclusions.

Let x be distance from the clamp, L>0 the span and EI(x)>0 a piecewise constant
flexural rigidity. A nonnegative integrable flap line load q(s) gives

```text
M(x) = integral_x^L (s-x) q(s) ds
y(L) = integral_0^L (L-x) M(x)/EI(x) dx
     = integral_0^L K(s) q(s) ds
K(s) = integral_0^s (L-x)(s-x)/EI(x) dx
K(0)=K'(0)=0; K''(s)=(L-s)/EI(s) almost everywhere.
```

Tonelli's theorem applies to these nonnegative bounded-support integrands.
K is continuously differentiable, strictly convex on [0,L] and piecewise cubic.
K has units m/N; q has N/m; y has m. Section steps preserve K and K'. A fixed
body load adds the same displacement to every candidate and remains unchanged.
The varied load is the caller-prescribed aerodynamic load only.

Fix F=integral q>0 and M=integral s*q; write mu=M/F. A nonzero ordinary density
requires 0<mu<L. If F=M=0, q=0 almost everywhere. F=0,M!=0 is impossible.

## A finite density cap

Suppose 0<=q<=c and ell=F/c. Feasibility is exactly

```text
ell <= L; ell/2 <= mu <= L-ell/2.
```

The total-force condition gives ell<=L. Moving bounded mass as far left as
possible gives q=c on [0,ell], hence minimum centroid ell/2. Reflection gives
the maximum L-ell/2. Conversely the uniform-density interval centered at mu
fits inside [0,L], has length ell and realizes both moments. Thus the criterion
is necessary and sufficient, including its closed boundaries.

For a feasible pair, a minimum is attained by

```text
q_min = c on [mu-ell/2,mu+ell/2], zero elsewhere.
```

For ell<L a maximum is attained by q_max=c on [0,a] and [b,L], zero elsewhere,
where

```text
a = ell*(L-ell/2-mu)/(L-ell)
b = L-ell+a.
```

The formulas give a>=0, b<=L and b-a=L-ell>0. Their occupied lengths sum to ell.
Their first moment is c*(a^2+L^2-b^2)/2=F*mu. If ell=L, feasibility forces
mu=L/2 and q=c almost everywhere; the density is unique.

For the minimum, let l(s) be the secant affine function of K through the two
loaded-interval endpoints. Convexity gives g=K-l<=0 inside and g>=0 outside.
For every feasible q, g*(q-q_min)>=0 everywhere: inside, q-c<=0; outside q>=0.
Both moment constraints cancel integral l*(q-q_min), proving
integral K*q >= integral K*q_min. For the maximum use the secant through a,b.
Now g>=0 on the loaded outer intervals and g<=0 on the empty gap, so
g*(q-q_max)<=0 and the inequality reverses. The same argument works when one
outer interval has zero length. Strict convexity makes equality unique almost
everywhere, except that the two extremizers coincide at the feasible centroid
boundaries or the full uniform case. No discretized load search is needed.

## No finite density cap

Jensen and the endpoint chord give the sharp relaxed bounds

```text
F*K(mu) <= y_aero <= F*mu*K(L)/L.
```

The relaxed lower measure is a point force F at mu. The relaxed upper measure
places F*(1-mu/L) at zero and F*mu/L at L. Strict convexity means neither bound
is attained by a nonzero ordinary integrable density with 0<mu<L. These are
infimum/supremum statements; point loads are not silently admitted to the
parent's distributed-load API.

Both are approached by the finite-cap extremizers as c increases without
bound. Quantitative certificates follow with

```text
C = max_sections (L-a_section)/EI_section
B = K'(L) = integral_0^L (L-x)/EI(x) dx
0 < y_min(c)-F*K(mu) <= F*C*ell^2/24
0 < F*mu*K(L)/L-y_max(c) <= F*B*ell.
```

The first bound uses K(s)<=K(mu)+K'(mu)*(s-mu)+C*(s-mu)^2/2 and the uniform
central interval's second moment ell^2/12. For the second, the nonnegative
endpoint-chord deficit is zero at both ends and has derivative of magnitude at
most B. Every point in the two loaded outer bands lies within ell of an end.
Integrating its deficit proves the bound without changing endpoint weights.
The registered finite approaches at cap ratios 16,256,4096 are numerical checks
of this written argument, not its sole justification.

For a prismatic unit-span/unit-rigidity beam at F=1,mu=1/2, the uncapped limits
are 5/48 and 1/6. Their ratio is 8/5. Uniform loading gives 1/8, strictly between
them: fixed total force and root moment alone permit substantial compliance
ambiguity even in this idealized operator.

## Application boundary

The study retains all eight parent authored cases and five cap labels, including
infeasibility and the parent's three outside-domain cases. Parent floating-point
outputs are compared with an exact interpretation of their printed inputs and
resolved stiffness values; the original results are not overwritten or called
exact rationals. The fixed body load is never redistributed. An aero density cap
below the source profile's peak is a new conditional class; that source profile
is explicitly excluded from the class even if its moments remain feasible.

This operator excludes centrifugal stiffening, shear compliance, dynamics,
twist, stress concentrations, aerodynamic feedback and identified physical
uncertainty. Its sharpness supplies no bound on a real spinning blade, no
qualified material allowable and no fatigue or aircraft conclusion. Actual
force/moment observations and cap identification would require an independent
measurement program. All inputs here remain exposed authored cases.
