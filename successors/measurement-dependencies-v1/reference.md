# Reduction dependency and sensitivity boundaries

Last updated: 2026-11-21

The 2011 source paper,pages6–7,describes acquisition/reduction and gives
P=2*pi*n*Q,J=V/(nD),CT=T/(rho*n^2*D^4),CP=P/(rho*n^3*D^5),
eta=J*CT/CP. Here Q is torque and n is revolutions per second.
Substituting the derived power yields CP=2*pi*Q/(rho*n^2*D^5)
and eta=V*T/(2*pi*n*Q). These are local algebraic deductions from the
explicit equations,not a new measured calibration.

For positive multiplicative post-reduction factors v,t,q,s,r,d on
V,T,Q,n,rho,D respectively,the exact normalized factors are

```
J:   v/(s*d)
CT:  t/(r*s^2*d^4)
CP:  q/(r*s^2*d^5)
eta: v*t/(s*q)
```

Thus a shared rotation error has CP exponent-2 when Q is fixed and P is
derived. Treating P as fixed instead is a different sensitivity experiment.
Density and diameter cancel from eta only while corrected V,T,Q,n are held
fixed. The 2015 fixture note explicitly models corrected thrust through net
force and induced-flow fixture drag. The 2011 paper also derives velocity
from pressure/density before further corrections. Those dependencies forbid
reading this cancellation as immunity to physical density/geometry error.

To expose that boundary,a separate uncorrected Pitot proxy uses
V0=sqrt(2*q_dyn*R*T_air/p_atm). At fixed thrust,torque and rotation its
efficiency factor is sqrt(qfactor*Tairfactor/pfactor). Three independent
single-input1%boxes are enclosed. This omits all inflow,wall and fixture
corrections and is never applied to the source rows. It demonstrates how
pressure/temperature can affect efficiency through velocity,without claiming
the full source reduction or its uncertainty has been reconstructed.

Eight authored positive factor boxes cover six isolated0.1%inputs and all
six inputs jointly at0.1%and1%. The numerical coincidence between an authored
0.1%box and the paper's reported RPM fluctuation does not make the box a
source error budget,calibration bound or confidence region. Exact monomial
extrema use endpoint signs. Separately combining marginal J/CT/CP factor
intervals yields an outer relaxation that permits incompatible input corners;
its extra width is not additional measured noise or probabilistic independence.

Each retained dynamic row uses its exact serialized J*CT/CP as the center,
with printed eta separately preserved. Eight negative-thrust rows remain
signed algebraic diagnostics,outside positive-thrust propulsion. Static J=0
has zero model propulsive efficiency;relative multiplicative velocity errors
cannot represent an unknown nonzero static-flow offset. No figure of merit
or metrological static-flow qualification is inferred.

Primary source parsing,integer root brackets and rational endpoint products
are checked by a separate Decimal-lexeme parser,all distinct factor corners,
direct normalized definitions and independently certified square roots.
Both share conventions,source review and frozen input bytes. The audit is
not an independent apparatus measurement or semantic proof of the review.
No source rows,old fits,curves,thresholds or failed outcomes are changed.

The [index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
and [release notes](https://m-selig.ae.illinois.edu/props/volume-1/releaseNotes.html)
establish the current corrected lineage. Their nine selected exact links
are checked locally. The group annotation[1] does not authenticate specimen
identity or a per-run date. Index note6 has wording that differs from the
paper's CP equations;that ambiguity is retained in the source review.
We use explicit equations and do not modify or re-correct the online data.

Raw channels,calibration/correction parameter sets,joint errors and per-row
environment/specimen records remain unbound. Hence all physical uncertainty
admissions stay refused despite arithmetic success. No physical efficiency,
RPM/material causality,native propeller map or operating authority follows.
