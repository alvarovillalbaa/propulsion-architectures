# Static coefficient prediction and an ideal-disk comparison

The [UIUC database](https://m-selig.ae.illinois.edu/props/propDB.html) supplies
published thrust/torque-derived propeller measurements. Its
[Volume 1 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
identifies static RPM sweeps and says the corrected online release supersedes
the earlier thesis tables. This study binds those online text bytes, not
digitized figures, geometry tables or the full archive. Requested source labels
are APC 10x5 Thin Electric, 10x7 Thin Electric and 10x7 Slow Flyer.

The [methods paper](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf),
page 7, defines n in revolutions per second and the conventional coefficients:

```
CT = T / (rho*n²*D⁴),   CP = P / (rho*n³*D⁵),
P = 2*pi*n*Q,          J = V/(n*D),
eta_propulsive = J*CT/CP.
```

At static V=0, J and propulsive efficiency are zero. Positive static thrust
still consumes positive shaft power. Figure of merit below is a different
normalization; it is not that propulsive efficiency, a motor efficiency or a
fuel-to-shaft efficiency. No coefficient is inserted into a frozen powertrain
or structural/material card.

## A fixed within-sweep prediction question

Both lowest distinct RPM groups are calibration. Repeated rows at either RPM
remain together; all higher groups are evaluation. Sorting preserves original
line IDs, so repeated RPMs do not overwrite observations. The models are fixed
before acquiring the selected source tables. Neither the split nor the 5%
maximum-relative-error diagnostic depends on outcomes. A file has 5–512 positive
powered-static rows and at least three distinct RPM groups, with bounded
32-character numeric tokens and scientific exponent magnitude at most 12.
Unsupported files remain whole-curve refusals rather than filtered samples.

Each coefficient y in {CT,CP} is fitted separately. The constant is the mean of
all calibration rows. The linear model y=a+b*x uses exact centered least squares:

```
b = sum((x-mean_x)*(y-mean_y)) / sum((x-mean_x)²),
a = mean_y-b*mean_x.
```

With two distinct x groups, the line passes through their within-group means.
That identity gives an independent construction which does not reuse centered
normal equations. The constant keeps all replicate weights; no population or
noise distribution is inferred from them. Evaluation predictions are retained
even if a linear extrapolation becomes nonpositive. There is no zero clipping,
postcapture curve selection or pooling across propeller labels.

Signed relative error is predicted/observed minus one. The report retains each
error, maximum and mean absolute relative errors, exact coefficient MSE and an
outward numerical RMSE bracket. Five percent is a descriptive modeling target,
not a sensor tolerance, coverage interval or flight acceptance criterion.
Higher-RPM evaluation within one published sweep does not create independent
specimens or a globally untouched holdout. Published broad trends were known
before registration and remain acknowledged.

## Figure of merit without invented dimensional conditions

[NASA's simplified momentum reference](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/propeller-thrust/)
motivates the ideal uniform actuator disk. For a static ideal disk of area A,
the momentum and energy relations give induced speed sqrt(T/(2*rho*A)) and
minimum model power Pideal=T^(3/2)/sqrt(2*rho*A). Substituting the coefficient
definitions and A=pi*D²/4 yields

```
FM = Pideal/P = sqrt(2*CT³/(pi*CP²)).
```

Density, speed and diameter cancel for matched coefficient normalization.
Thus this study need not invent actual density, measured diameter, thrust in N
or shaft power in W from incomplete environmental metadata. It compares the
published coefficient pair with an idealized reference, not a newly measured
loss decomposition. FM above one is retained as a source/reference diagnostic,
not clipped or declared a discovery against physics. A bracket overlapping one
is explicitly unresolved at the numerical reporting scale.

## Numerical enclosure and independent arithmetic

Source decimal strings are exact serialized inputs. That convention preserves
their numerical meaning but supplies no measurement uncertainty. Primary exact
rational arithmetic bounds pi using Machin's identity and the next omitted
term in each alternating arctangent series. For positive squared quantity s,
integer square-root comparisons bound sqrt(s)*10^12, rounded outward.

The independent implementation parses numeric lexemes through Decimal into
integer rational pairs, fits by the two group means, and uses the separate
identity pi=4*(atan(1/2)+atan(1/3)). Its square-root brackets use integer bisection.
Both reconstruct every row, split, model coefficient, metric and outcome.
They share the written physical/coefficient definitions, not numerical kernels.
These are arithmetic bounds of serialized values; they do not enclose source
metrology, corrections, environmental variability or physical model discrepancy.

The acquired source curves do not provide this repository's spanwise loads,
stress histories, blade damping, attachment compliance, material properties,
fatigue life or aircraft feasibility. Static adequacy does not qualify forward
flight, dynamic response or an operating envelope. Rights, specimen/lot identity,
source covariance and an independent calibration campaign remain separate work.
