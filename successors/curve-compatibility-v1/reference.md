# Sharp regularity-conditional coefficient compatibility

Last updated: 2026-11-19

The six files selected in [the parent study](../advancing-propeller-v1/README.md)
contain printed J, CT, CP and eta. This successor asks whether each channel
could be one common function of J across a nominal low/high-RPM pair, under a
declared regularity assumption and vertical allowance. No affine interpolant,
smoothing fit or shared specimen identity is presumed.

## Representation and assumptions

Use each printed J center as an exact mathematical coordinate x_i. CT and CP
receive separate closed printing intervals [l_i,u_i], with half a unit in the
last printed decimal place. These boxes are a representation hypothesis only.
J rounding, instrument error, covariance and physical uncertainty are excluded.
Signed values, including negative thrust, remain. Eta lexemes are retained for
source identity but impose no extra constraint; channels are not a joint
propulsive-efficiency fit. All quantities below are dimensionless.

For epsilon>=0 demand l_i-epsilon<=f(x_i)<=u_i+epsilon. Compare two families:

- LIPSCHITZ: |f(x)-f(y)|<=L|x-y|.
- NONINCREASING_LIPSCHITZ: f is nonincreasing and has slopes bounded in
  magnitude by L. This shape is an authored hypothesis, not a universal
  propeller law; individual-run violations must remain visible.

L and epsilon are diagnostic coordinates. No physically justified cap or
metrology tolerance has been supplied. LOW and HIGH denote file RPM labels,
not authenticated paired specimens, equal environment or controlled causal
interventions. A positive pooling cost alone does not identify an RPM effect.

## Exact feasibility, dual obstruction and primal extension

Define the directed cost

    d(i,j)=|x_j-x_i|                 for LIPSCHITZ,
    d(i,j)=max(x_j-x_i,0)            for NONINCREASING_LIPSCHITZ.

Both costs satisfy the directed triangle inequality. Every admissible function
requires f(x_i)-f(x_j)<=L*d(i,j). Hence all ordered source pairs must satisfy

    l_i-u_j-L*d(i,j) <= 2*epsilon.

This is also sufficient: define on the closed union span

    g(x)=max_i [l_i-epsilon-L*d(x_i,x)].

Each cone has the required regularity, as does their finite maximum.
At each source point g(x_j)>=l_j-epsilon; the pair inequalities also give
g(x_j)<=u_j+epsilon. Thus g is an explicit feasible extension, including
duplicate coordinates. This proves the exact allowance

    epsilon_star(L)=max(0,max_(i,j)[(l_i-u_j)/2-L*d(i,j)/2]).

An active ordered pair supplies a matching lower certificate. When the value
is zero, nonnegativity supplies that certificate. The function is continuous,
convex, nonincreasing and piecewise affine for all L>=0. Its infinite-slope
floor is the maximum nonnegative intercept among zero-cost pairs. In the
monotone family this can remain positive because of a rise inside a single run;
without monotonicity, distinct coordinates alone have no such obstruction.

The primary constructs the complete upper envelope of affine pair lines by an
exact stack algorithm, preserving active witnesses and all breakpoints. This
certifies a continuous tradeoff, not a maximum over six slope samples.
Equal-slope lines keep the greatest intercept; tied witnesses are represented
by one deterministic pair and are not claimed unique.

For a fixed budget epsilon, a zero-cost line with intercept above epsilon
proves IMPOSSIBLE_FOR_ANY_L. Otherwise

    L_min=max(0,max_(d>0)[(l_i-u_j-2*epsilon)/d]).

At positive L_min a tight pair proves the lower bound and g supplies a primal.
At L_min=0 the primal and L>=0 prove optimality. No extrapolated coefficient
accuracy outside the union span or error probability is implied.

## Separate source and certificate verification

The auditor parses lexemes through Decimal into exact rationals, without
importing the primary parser, hull algorithm or study. For every reported
envelope segment it verifies the active pair and domination of all source-pair
lines at both endpoints. Affinity proves domination throughout each bounded
segment. On the last unbounded segment it checks the left endpoint and all
slopes. Ordered coverage, continuous joins and increasing envelope slopes
complete the certificate for every L>=0.

For each diagnostic query it verifies the reported cone assignment against
every source interval and ordered pair. A separate path algorithm propagates
reachable intervals forward along sorted coordinates, then constructs a
backward feasible assignment using adjacent slope/shape constraints. The two
primal assignments need not coincide. Budget lower/obstruction certificates
are checked directly. Written extension mathematics and exact rational
arithmetic are shared assumptions; this is not machine-checked formal proof
or independent empirical replication.

LOW, HIGH and POOLED are processed independently for all 36 families. At each
of six declared caps, the pooled optimum cannot be below either single-run
optimum. The excess above their maximum isolates the additional mathematical
constraint from pooling, conditional on the representation and regularity.
These 72 sampled comparisons do not claim to locate the maximum pooling cost
over every possible cap. All 144 budget decisions retain impossibility cases.

## Source context and physical boundary

The [UIUC Volume1 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected on 2026-11-19 for Version3 metadata, RPM link semantics and
the correction note. Its online tables supersede the older thesis tables;
this stage reuses the parent's already retained corrected bodies in place.
No second fixture correction or new GET is performed.

[Brandt and Selig2011, page1](https://m-selig.ae.illinois.edu/pubs/BrandtSelig-2011-AIAA-2011-1255-LRN-Propellers.pdf)
was inspected for the test context: sweeps vary tunnel speed at nominally fixed
RPM and report coefficients across advance ratio. That context motivates
checking common-curve assumptions; it does not justify a numerical slope cap,
identify a common specimen for these files, or isolate a Reynolds cause here.
No paper uncertainty value, material property or geometry is imported.

All data are already exposed, with no untouched holdout or new physical sample.
Rights and specimen/metrology review remain open. There is no native component
map admission, aircraft/material inference, hardware or operating authority.
