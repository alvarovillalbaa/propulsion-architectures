# Shared geometry in the three-observable inverse

The [parent beam weak form](../blade-shear-v1/reference.md) and
[stationary torsion derivation](../torsion-observation-v1/reference.md) remain
the forward models. Geometry is a common input,so assigning an independent
torsion-only Q error does not represent dimensional metrology of the same part.

For a simple crossing,Kx=kappa Hx with K=B+sigma Q and
H=h^2M-Geff. Write eta=r0/L,tau=t^2/(12L^2),sigma=kappa_s G/(E tau).
Physical RPM is proportional to sqrt(E/rho)*t/L^2*sqrt(kappa).
Stationarity of the symmetric quotient gives

```
s = sigma*x'Qx/(2*x'Kx)
u = -tau*(h^2+1)*x'Rx/(2*x'Hx)
v = eta*x'T_eta*x/(2*x'Hx)
```

R is the section-rotation mass form and T_eta is the derivative of the
centrifugal tension form. The h^2+1 factor retains both rotary inertia and
negative section-spin potential. The log-geometry row in L,t,c,r0 is
`(-2+2s-2u-v,1-2s+2u,0,v)`. Chord cancels from this uniform flap model.
The row sums to−1. Differentiating the denominator,not only elastic
stiffness,is necessary for both tau and hub geometry.

The selected section3.2.5 of [Harvey1993](https://ntrs.nasa.gov/api/citations/19990052618/downloads/19990052618.pdf),
printedp15/PDFp29,was reread for generalized eigenvalue shape sensitivity.
No wing geometry or results are imported;the crossing-specific chain rule is
derived above from the inherited forms. The full thesis was not audited.

For torsion,f=1/(4L)*sqrt((G/rho)J/Ip). Differentiate the tanh series in
[Chen and Howell2018,Eq2](https://link.springer.com/article/10.1186/s10033-018-0214-9).
The selected equation and adjacent definitions were reread;no mechanism data
are used. For r=t/c,S=sum_odd tanh(x)/n^5,x=n*pi/(2r),X=sum_odd x*sech^2(x)/n^5,
and a=192r/pi^5,the thickness derivative is
`T=1-t^2/(c^2+t^2)-a*(S-X)/(2*(1-a*S))`.
Its geometry row is `(-1,T,-T,0)`,again summing to−1.

An independent positive Prandtl series uses r=c/t and
w_mn=1/[m^2 n^2(m^2+n^2r^2)]. Then
`T=sum(w_mn*n^2r^2/(m^2+n^2r^2))/sum(w_mn)-t^2/(c^2+t^2)`.
Both omitted positive sums are bounded by the inherited positive tail bound;
directed Decimal sums enclose their partial sums. The quotient bounds enclose
the section derivative within the Saint-Venant model. Primary tanh derivatives
are numerical points;the finite beam derivatives have no continuum enclosure.

For material groups (a,c,k)=(ln(E/rho),ln(G/rho),ln(kappa_s)),let J be the
parent material Jacobian and H the shared geometry Jacobian. The local inverse
is `dgroups=J^-1*(efrequency-H*dgeometry)` and
`dnu=(1+nu)*(da-dc)`. Exact rational operations on saved numerical coefficients
give box radii and attaining witnesses;the independent audit enumerates every
vertex. Authored sets concern logged readings and dimensions,not probabilities.

The common-scale profile sets every dimensional log error to zeta. Since
H*(1,1,1,1)=(-1,-1,-1),both a and c shift by2*zeta,while k and nu are unchanged.
This is an exact model similarity,not evidence that practical metrology errors
are common. The shape profile sets logL=zeta and adds separate perturbations to
log(t/L),log(c/L),log(r0/L). Its common component cancels from nu but its shape
components generally do not. It is a different admissible set from independent
absolute-dimension errors and must not be compared as equal metrology budgets.

With geometry free,the full three-by-eight Jacobian has rank3 and nullity5.
Common material scale is still invisible;four geometry variations can each be
hidden by material-group changes. Uniform geometry/material similarity is one
such combination. A known density alone does not fix unknown geometry.
Measurement identity,actual section dimensions,clamp and model discrepancy,
independently informative tests and a nonlinear uncertainty analysis remain
required. No empirical calibration,coupled rotor prediction or allowable follows.
