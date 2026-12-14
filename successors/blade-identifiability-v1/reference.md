# Material information in two rotating-beam crossing frequencies

The [parent two-field energy](../blade-shear-v1/reference.md) remains the
physical model. This successor asks an inverse question about that model,
without changing its fields,loads,material source or boundary conditions.

For K(sigma)=B+sigma*Q and H_h=h²*M-G, a simple positive crossing satisfies
K*x=kappa_h*H_h*x. Differentiating the symmetric generalized problem gives

```
d ln(kappa_h)/d ln(sigma) = sigma*(x' Q x)/(x' K x)
s_h = d ln(RPM_h)/d ln(sigma) = weighted_shear/(2*elastic)
```

This derivation uses stationarity of the eigenvalue quotient;derivatives of
the normalized vector cancel. The NASA-hosted [Harvey1993 thesis](https://ntrs.nasa.gov/api/citations/19990052618/downloads/19990052618.pdf),
section3.2.5,printedp15/PDFp29,provides the general symmetric eigenvalue-
sensitivity context. Its extracted text was read for that section;the full
183-page thesis was not audited and no wing parameters/data were imported.
The [NIST publication abstract](https://www.nist.gov/publications/contactless-mode-selective-resonance-ultrasound-spectroscopy-electromagnetic-acoustic)
describes mode-selective elastic-constant inference. Only the abstract was
read;its copper measurements and accuracy do not transfer to this blade.

## Structural ambiguity before numerical conditioning

At fixed geometry, RPM_h is proportional to sqrt(E/rho) times a function of
sigma,where sigma is proportional to kappa_s*G/E. Consequently every frequency
is unchanged by common scaling of E,G,rho,or by reciprocal scaling of G and
kappa_s. Two roots cannot identify four independent absolute material/section
parameters. The full log-Jacobian has rows
`(1/2-s_h,s_h,-1/2,s_h)` for `(E,G,rho,kappa_s)` and exact null directions
`(1,1,1,0)` and `(0,1,0,-1)`.

The potentially distinguishable groups are a=ln(E/rho) and
b=ln(kappa_s*G/E). Their two-row Jacobian is `J=[(1/2,s2),(1/2,s3)]`.
It has local rank2 only when s2 differs from s3. This local rank does not
establish a unique global inverse. Nearly equal derivatives amplify reading
errors even when each forward root is numerically precise.

For authored independent bounds |e2|,|e3|<=epsilon in log RPM,
`db=(e3-e2)/(s3-s2)` and
`da=2*(s3*e2-s2*e3)/(s3-s2)`. Exact rational arithmetic on the saved numerical
coefficients gives the four box vertices and row-sum radii. This is a bounded
linearization exercise,not a probability model or nonlinear confidence set.
If kappa_s is independently fixed and isotropy is imposed,then
`dnu=-(1+nu)*db`;otherwise nu remains confounded with the section correction.

The missing physical evidence is substantial:geometry metrology,material
identity/density,mode assignment,boundary compliance and shear-factor validity,
plus independently informative shear/torsion/shape observations. The NASA
partial E/rho card and authorednu/kappa_s do not supply those measurements.
Strength,fatigue and assembled-rotor qualification remain separate.
