# Shared J for thrust and power coefficient functions

Last updated: 2026-11-19

The [parent study](../coordinate-boxes-v1/reference.md) allowed CT and CP to
choose different positions inside each row's J printing box. Here both
coefficient functions must use one shared coordinate vector. Every source row,
printing interval, shape class, common slope cap L and common absolute error
budget epsilon is inherited. This normalization is a diagnostic convention,
not a physical channel weighting or metrology model. Eta lexemes remain source
identity only and do not impose an additional efficiency constraint.

For a fixed J vector, the two coefficient functions exist independently once
each channel's interval constraints are feasible. Their common required budget
is therefore max(epsilon_CT(J),epsilon_CP(J)). But minimization over J need not
commute with that maximum:

    max(min_J epsilon_CT, min_J epsilon_CP)
        <= min_J max(epsilon_CT(J),epsilon_CP(J)).

The left side is the exposed parent independent-channel baseline. This study
computes the right side exactly at six inherited caps. It retains all equalities
and strict increases; a positive result is not required.

## Eliminate coefficient values using the interval-extension theorem

The parent interval theorem states that, at fixed coordinates, a Lipschitz
function fits [l_i-epsilon,u_i+epsilon] exactly when all ordered pairs satisfy
l_i-u_j-L*|x_j-x_i|<=2epsilon. The cone maximum gives a matching function.
The nonincreasing class uses directed distance max(x_j-x_i,0).

Fix a permitted coordinate order and positive L, and put X_i=L*x_i. For i<j,
the unrestricted class requires

    X_j-X_i >= l_i^k-u_j^k-2epsilon,
    X_j-X_i >= l_j^k-u_i^k-2epsilon,

for each channel k. The nonincreasing class requires only the first separation,
plus epsilon>=(l_j^k-u_i^k)/2 to exclude an incompatible rise. In both classes
the order also requires X_j-X_i>=0, while L*a_i<=X_i<=L*b_i.

For each ordered pair keep the largest positive separation intercept c_ij
over the allowed channel/orientation choices, retaining its source witness.
Other intercepts are dominated at every epsilon>=0; nonpositive ones are
dominated by the order bound. This exactly couples the channels through J.
No approximate coefficient interpolation or general-purpose LP solver is needed.

## Finite path solution and exact lower certificates

The separation inequalities form a directed acyclic graph along the order.
A path starts from a coordinate lower bound, traverses order arcs of weight0
and m coefficient-gap arcs of weight c-2epsilon, and ends at an upper bound.
Adding its inequalities gives

    epsilon >= [L*a_start + sum(c) - L*b_end]/(2m), m>=1.

An order-only path must already respect the coordinate boxes. Monotone-rise
floors and epsilon>=0 supply the remaining lower bounds. Dynamic programming
keeps the largest intercept ending at each row for each gap count m. Every
path has at most n-1 gap arcs, so all these bounds are covered by a finite
calculation; no search over a discretized epsilon or convergence threshold is
used. The active path is retained as a dual certificate, with channel and row
identities for every gap. A chain can switch from CT to CP.

At the maximum lower bound, compute earliest positions by

    X_j=max(L*a_j, max_(i<j)[X_i+max(0,c_ij-2epsilon)]).

Every path bound has been enforced, so these positions stay below L*b_j.
They simultaneously satisfy all channel-pair separation inequalities. Recover
x_j=X_j/L and construct both coefficient cone extensions at that same vector.
This proves the bound is attained. A feasible shared-coordinate primal and a
tight path/floor certificate therefore prove each order optimum directly.

At L=0 both functions are constant. The optimum is the maximum of zero and
each channel's interval-overlap requirement (max l-min u)/2. The constant
functions provide primals; a tight channel pair gives the lower certificate.

## Order coverage and worst-case quantifier

As in the parent, different-center J printing boxes are disjoint or touch;
equal-center groups have identical boxes. Enumerate every order inside those
groups, refusing other overlap structures and excessive order counts. Touching
different-center boxes use their canonical order: a true coordinate tie forces
the function values to agree, so this loses no feasible function pair. The
independent auditor verifies the order set by a separate topological enumeration.
Taking the minimum of all certified order optima proves the global shared best.

The maximum over coordinates does commute with the channel maximum:

    max_J max(epsilon_CT(J),epsilon_CP(J))
        = max(max_J epsilon_CT,max_J epsilon_CP).

Thus the exact joint worst allowance equals the maximum of the parent's two
worst allowances. It is also checked anew using raw interval pair bounds and
one attained shared coordinate vector, with both channel functions feasible.
“Compatible for every coordinate vector” means forall J exists a possibly
different function pair; it does not identify a single fixed pair for all J.

For each of108queries and four budgets, classify budget<shared_best as
IMPOSSIBLE_FOR_ALL_COORDINATES, budget>=joint_worst as
COMPATIBLE_FOR_EVERY_COORDINATE_VECTOR, and the remainder COORDINATE_DEPENDENT.
Separately report any case that independent channel minima would admit but
the shared minimum excludes. These432views are nested mathematical diagnostics,
not independent experiments or physical acceptance decisions.

## Worked shared-coordinate counterexample

The [authored fixture](counterexample.json) has x_left=0,x_right=2 and
x_middle in[1/2,3/2], with L=1. CT values are(3/2,0,0), CP values(3/2,3/2,0).
Each channel fits exactly by choosing its own middle position: CT uses3/2,
CP uses1/2. A shared middle position must provide both separations, so

    x_middle >= 3/2-2epsilon,
    2-x_middle >= 3/2-2epsilon,
    epsilon >= 1/4.

At x=(0,1,2), CT=(5/4,1/4,1/4) and CP=(5/4,5/4,1/4) attain1/4 and are both
nonincreasing1-Lipschitz. The same counterexample therefore works for both
shape classes. It is T2 mathematics and adds no physical source row.

## Independent proof boundary and source context

The auditor imports no primary parser,DP,primal constructor or study. It
reparses Decimal lexemes into rationals, verifies topological order coverage,
checks every original coordinate/value box and all channel/shape pairs, then
adds only valid source separation inequalities along each lower certificate.
Constant and monotone-floor witnesses are checked directly. This independently
checks the certificates without rerunning the primary optimization algorithm.
The written interval-extension theorem, parent scalar proof results, source
records and exact-rational arithmetic remain shared assumptions. No formal
proof checker or independent empirical replication is claimed.

[Miné2006, section3.1](https://perso.lip6.fr/Antoine.Mine/publi/article-mine-HOSC06.pdf)
was inspected on 2026-11-19 for weighted difference-constraint context. The
path-gap formulation and certificate derivation are given above; this stage
does not use the parent's octagonal/Bellman-Ford optimizer or import it.
The [UIUC Version3 index](https://m-selig.ae.illinois.edu/props/volume-1/propDB-volume-1.html)
was inspected for RPM-label,coefficient and correction context. No physical
coordinate uncertainty,independent errors,channel covariance or slope bound is
established by printed digits. No common specimen,Reynolds/material effect,
physical RPM-invariance test,native map admission,aircraft validity,hardware
authority or publication follows. Rights and metrology review remain open.
Only the six caps are optimized; continuous shared-coordinate tradeoffs and
minimum-slope optimization remain separate questions.
