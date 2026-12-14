# Advancing propeller coefficients: derivation and proof boundary

The [UIUC 2015 correction note](https://m-selig.ae.illinois.edu/props/volume-1/uiuc-props-wind-tunnel-correction-new.pdf)
defines J=V/(nD), CT=T/(rho n²D⁴), CP=Pshaft/(rho n³D⁵) and eta=J CT/CP.
Here n is revolutions per second. The source index says its online tables
incorporate newer fixture corrections than the 2005 thesis; those corrections
are not applied again. The published eta column is retained separately from
the ratio of the other printed columns. Their rounding can differ.

## Ideal disk comparison

For an ideal, steady, incompressible, unbounded axial actuator disk, with no
swirl and positive thrust, mass continuity and momentum give
T=2 rho A vi(V+vi), where A=pi D²/4 and vi is induced speed at the disk.
The shaft power equals T(V+vi) in this idealization. Thus with u=vi/(nD),
u²+J u=2 CT/pi and the nonnegative root is
u=(sqrt(J²+8 CT/pi)-J)/2. Consequently
CPideal=CT[J+sqrt(J²+8 CT/pi)]/2.

For J=0, propulsive efficiency TV/P is zero even though thrust and ideal power
can be positive. Static figure of merit is a different quantity. For J>0,
CPideal includes both useful thrust power and induced power. A positive
CP-CPideal at a printed point is a conditional comparison with this ideal
disk; it does not identify profile, swirl, fixture or other loss components.
Nor does a negative printed difference alone establish physical impossibility:
coefficient and test uncertainty have not been calibrated here.

NASA's [momentum explanation](https://www.grc.nasa.gov/www/k-12/airplane/propanl.html)
motivates the idealization. No blade-element law, airfoil polar, material,
geometry, tunnel-wall correction or installed-aircraft model is inferred.

## Complete maxima of the declared interpolants

On one measured-coordinate interval, declare CT=aJ+b and CP=cJ+d. This is an
authored representation of the printed samples, not an enclosure of the
physical curve. Restrict to CT>=0 and CP>0. With CP positive at both endpoints,
it is positive throughout. A CT sign change is clipped at its exact zero;
negative-thrust portions remain recorded as excluded from propulsive maxima.
Cells with a nonpositive power endpoint are explicitly excluded in full.

eta=J(aJ+b)/(cJ+d). Its derivative has the sign of
D(J)=acJ²+2adJ+bd; the denominator (cJ+d)² is positive.
D'=2a(cJ+d). If a<0, D decreases strictly, so exactly one interior maximum
exists when D(left)>0>D(right). Otherwise endpoints suffice. If a>=0, D
increases or stays constant: any stationary point is a minimum or a flat
case, so endpoints suffice for the maximum. This proves candidate completeness
without relying on a dense sample grid. Equal candidates are retained.

The primary bisects D with rational signs to width at most 2^-48, then bounds
eta by affine interval corners. Every segment endpoint is also a candidate;
the global value lies between the largest candidate lower and upper bounds.
These are arithmetic enclosures of the chosen piecewise rational function.
A maximum at the observed support boundary is not an identified physical
optimum. No curve is extended to static J=0 or to an unobserved peak.

The separate audit uses Decimal quadratic roots instead of primary bisection,
and Gauss-Legendre pi instead of Machin series. It independently parses source
lexemes and rebuilds rounding corners, clipped supports and all candidate
values. Exact certificates and finite Decimal cross-checks share this written
derivation. They are not a formal proof assistant or new experimental evidence.

Half-last-decimal boxes are a stated rounding hypothesis only. Simultaneously
varying printed J,CT,CP in a box is a conservative arithmetic consistency test;
it supplies no statistical independence, physical coverage or metrology.
