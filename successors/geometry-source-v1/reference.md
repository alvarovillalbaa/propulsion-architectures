# Continuous chord discrepancies between two published representations

The old [static coefficient study](../uiuc-static-v1/README.md) did not identify
a blade geometry. [UIUC Volume 1](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
describes approximately digitized geometries. [APC](https://www.apcprop.com/propeller-technical-data/)
publishes separate current station tables with explicit radius and conventions.
These files have matching commercial labels, without authenticated specimen,
lot, revision or metrology correspondence. All selected tables were browser
exposed before this descriptive protocol; no untouched holdout is claimed.

Set x=r/R and y=c/R. UIUC supplies both directly. Normalize APC inch station
and chord by its declared radius in inches; no unit conversion or nominal size
is needed. Define each profile by linear interpolation between its retained
rows and compare only the intersection of source domains. All union knots
are kept. Linear interpolation is a modeling choice, not a bound on a true blade.

On one union cell [a,b], write yu=u0+u1*x, yv=v0+v1*x and D=yv-yu.
For k=0,1,2,3 the exact chord moment is

```
Mk = integral(a..b, x^k*y(x) dx)
   = y0*(b^(k+1)-a^(k+1))/(k+1)
     + y1*(b^(k+2)-a^(k+2))/(k+2).
```

These moments are geometric weights that future aerodynamic models may use
with additional laws. They are not force, torque, mass, inertia or measured
projected disk area. In particular, twist and sweep prevent equating the
section-chord integral to the manufacturer's projected-area summary.

The absolute value of an affine D is convex; its maximum on a cell occurs at
an endpoint. The continuous supremum is therefore exactly the maximum over
the complete union knots. The signed difference integral can cancel; the
absolute integral splits at the exact root -D0/D1 when it lies inside a cell.
The squared difference is a quadratic and is integrated exactly. Normalize
L1 by the UIUC chord integral and squared difference by common span length;
these are descriptive relative discrepancy and mean-square chord difference.

Suppose two uniform error bands around these continuous profiles have radii
epsilon_u and epsilon_v in c/R. Their pointwise intersections are nonempty for
all x iff `epsilon_u+epsilon_v >= max|D|`. Thus max|D| is the smallest combined
uniform allowance, and max|D|/2 is the smallest equal allowance. This condition
does not estimate either source's uncertainty or establish that they measure
the same specimen. No physical confidence interval, revision attribution or
numerical adequacy threshold is inferred from the required allowance.

The independent audit uses Decimal lexemes, barycentric interpolation and
five-point Boole quadrature. Its nodes are a+i*(b-a)/4, with weights
`(b-a)/90 * [7,32,12,32,7]`. The rule is exact for polynomials through degree5,
covering all degree4 weighted chord polynomials and degree2 difference squares.
Absolute differences use the same stated rational zero split through a
separately coded endpoint-sign construction. This is independent arithmetic
under shared semantics, not an independent measurement or formal proof system.

APC defines twist and chord with mold LE/TE parting lines; the simple UIUC beta
header does not establish the same angle datum. Raw values remain available,
without a physical angle error, airfoil-polar fit or blade-element prediction.
Material inputs, density, frequencies and weights in APC's footer are not
imported into old material or durability cards. Actual geometry, polars,
environment, uncertainty and specimen lineage remain necessary for coupling.
