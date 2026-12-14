# Coordinate boxes, realizable geometry and compatibility quantifiers

Last updated: 2026-11-19

The [parent study](../curve-compatibility-v1/reference.md) fixed printed J centers.
Here each J lexeme defines a closed half-last-digit box [a_i,b_i]. CT/CP retain
their previous printing boxes [l_i,u_i], expanded by an extra epsilon>=0.
These are independent printing hypotheses, not instrument uncertainty,
covariance or probability intervals. Six exposed files and all106signed rows
are reused in place. No numerical metrology bound is inferred from format.

At each of six inherited slope caps L, compute exactly:

    best(L)  = min_(x_i in[a_i,b_i]) epsilon_star(x,L),
    worst(L) = max_(x_i in[a_i,b_i]) epsilon_star(x,L).

Here epsilon_star is the optimum over coefficient functions in the chosen
Lipschitz or nonincreasing Lipschitz class. The worst bound means **for every
coordinate vector there exists a compatible function** at that allowance.
It does not assert one common function works for all coordinate vectors.
Channels are analyzed separately: CT and CP may choose different x_i. This
study therefore does not calibrate a common coordinate vector for both channels.

## Pair bounds and why the optimistic one is insufficient

For fixed coordinates, the parent theorem gives

    epsilon_star(x,L)=max(0,max_ij[(l_i-u_j-L*d(x_i,x_j))/2]),

where d=absolute separation for Lipschitz and d=max(x_j-x_i,0) for the
nonincreasing family. Minimizing d independently for each pair gives the exact
worst bound, because two maxima commute. For Lipschitz the minimum distance
is max(0,a_j-b_i,a_i-b_j); for monotone shape it is max(0,a_j-b_i).
An active pair can attain that distance; other coordinates stay inside their
boxes. The cone extension supplies a compatible function at worst(L), and
the active pair proves sharpness. Nonnegativity covers a zero optimum.

Independently maximizing pair distances instead gives only a necessary lower
bound on best(L). One coordinate cannot generally maximize every separation
simultaneously. The [authored three-point fixture](counterexample.json) has
centers0,1,2, half-width1/2, exact values0,2,0 and L=1. Each adjacent pair can
separate by2, so its optimistic pair bound is zero. But their combined span
is at most3, whereas zero allowance would need4. Allowance1/4 is both necessary
and attainable at x=(-1/2,1,5/2), y=(1/4,7/4,1/4). This fixture is T2 mathematics,
not another physical sample.

## Complete coordinate order coverage

The source boxes have three-decimal J centers. Different-center boxes are
disjoint or touch; repeated-center boxes are identical. All possible orders
within repeated-center groups are enumerated. For these files there are only
two such groups, one in each pooled APC Thin Electric label, each with two rows.
Touching boxes of different centers use their canonical order without losing
a feasible function: if their actual coordinates coincide, function values
must coincide as well. Other partial overlaps, unequal repeated-center boxes
or more than16orders are refused rather than dropping alternatives.

The independent auditor enumerates the same complete order set by topological
sorting forced nonoverlap precedences instead of the primary group-product
algorithm. Source data are already exposed; this coverage observation and
the freeze are not external preregistration or independent holdout evidence.

## Exact optimum for each order at positive L

For an ordered coordinate vector, Lipschitz continuity is equivalent to both

    U_i=y_i+L*x_i and V_i=-y_i+L*x_i

being nondecreasing along the order. Coordinate boxes impose
2L*a_i<=U_i+V_i<=2L*b_i; coefficient boxes impose
2(l_i-epsilon)<=U_i-V_i<=2(u_i+epsilon). Recover
x_i=(U_i+V_i)/(2L), y_i=(U_i-V_i)/2. Nondecreasing U,V also guarantee ordered
x and |delta_y|<=L*delta_x, including coincident coordinates.

For nonincreasing Lipschitz functions instead use

    U_i=y_i+L*x_i and V_i=-y_i.

Both are nondecreasing. Then L*a_i<=U_i+V_i<=L*b_i and
-u_i-epsilon<=V_i<=-l_i+epsilon. Recover x_i=(U_i+V_i)/L, y_i=-V_i.
These constraints encode the shape and slope exactly, without adding a
straight-interpolant accuracy assumption. Piecewise linear extension through
any certified ordered assignment establishes existence on its span.

All inequalities have octagonal form +/-z_i+/-z_j<=A+B*epsilon, with B>=0.
Introduce signed potential nodes z_i and -z_i. A two-variable inequality
s*z_i+t*z_j<=c gives both edges (-t*z_j)->(s*z_i) and
(-s*z_i)->(t*z_j), each of weight c. A unary inequality s*z_i<=c gives an
edge (-s*z_i)->(s*z_i) of weight2c. This coherent graph is feasible over
the rationals exactly when it has no negative cycle.

For completeness, any graph potential solution p folds into original
variables z_i=(p_(+i)-p_(-i))/2. Adding the two coherent edge inequalities
shows that the folded values satisfy the original octagonal inequality.
Conversely any original solution supplies signed potentials, proving
equivalence without a canonical strong-closure implementation.

At epsilon0=0, scaled-integer Bellman-Ford either returns potentials or a
negative closed cycle. A cycle with sums A_C,B_C requires
epsilon>=-A_C/B_C. Raise epsilon to that exact root and repeat. Every update
is strict and each cycle can be active at most once, because all B_C>=0.
The graph has finitely many simple cycles. The implementation has an explicit
256-update limit and retains a failure if it is exhausted; no rounded search
or silently approximate optimum is substituted. Integer edge arithmetic after
common-denominator scaling does not constrain the original variables to an
integer lattice: folded coordinates and values remain rational.

A final feasible assignment and a tight positive-B cycle prove each positive
order optimum. At epsilon=0 nonnegativity is the lower certificate. When L=0,
the function is constant and the exact interval-overlap allowance is used
without the invertible transform. Taking the minimum across every admissible
order proves best(L), with all losing order optima retained.

## Independent audit and budget meanings

The auditor imports no primary graph builder, optimization routine, Bellman-Ford
or study. It reparses Decimal lexemes into exact rationals, independently
expands original source inequalities into symbolic graph edges, checks every
closed cycle and its exact affine lower bound, and verifies each primal in
the original x,y coordinates against all source boxes and slope/shape pairs.
These certificates avoid repeating the primary optimization algorithm. The
written transforms, source records and exact-rational arithmetic are shared;
there is no machine-checked formal proof or independent empirical replication.

At each inherited budget e classify:

- e<best: IMPOSSIBLE_FOR_ALL_COORDINATES.
- e>=worst: COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR, with function allowed to
  depend on the coordinate vector.
- best<=e<worst: COORDINATE_DEPENDENT; both compatible and incompatible
  coordinate vectors are certified to exist.

The closed finite boxes and continuous finite pair formula ensure extrema
are attained. All216queries and864budget views remain. Only these six slope
caps are optimized here; the parent's continuous fixed-coordinate tradeoff is
preserved and is not relabelled a continuous unknown-coordinate result.

## Sources and applicability

[Miné2006, sections2.2 and3.1, Theorems1–2](https://perso.lip6.fr/Antoine.Mine/publi/article-mine-HOSC06.pdf)
were inspected on 2026-11-19 for coherent signed representations and rational
octagon satisfiability via negative cycles. This study's coordinate transforms,
parametric cycle roots and certificates are derived above; it implements no
abstract interpreter or integer octagon domain.

The [UIUC Version3 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected for RPM labels, wind-tunnel coefficient scope and corrected-data
lineage. Nothing on that page authenticates specimens, supplies numerical
coordinate uncertainty or establishes independent errors for these six files.
The half-last-digit intervals are explicitly conditional printing boxes.
Rights and metrology review remain open. No material/Reynolds attribution,
physical RPM-invariance test, native component admission, aircraft validity,
hardware, publication or operating authority follows.
