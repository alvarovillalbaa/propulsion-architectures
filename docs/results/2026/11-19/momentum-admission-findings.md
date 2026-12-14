# Ideal-disk admission over entire coefficient-function classes

The [new successor](../../../../successors/momentum-admission-v1/README.md)
adds an explicit power/thrust coupling to the earlier curve-class diagnostics.
All115previously compatible queries contain pairs that satisfy the conditional
ideal-disk gate over their entire support. For every admitted thrust function,
the admitted upper power envelope suffices. In44queries every admitted pair
passes;in71there is an admitted violating pair. All317incompatible queries stay
in the432query denominator. No source row or previous result has changed.

Here the source-admitted class means coefficient boxes and regularity before
power positivity is imposed. Its corners include P_lo even where that function
is nonpositive. The all-pair quantifier concerns this class;it must not be
transferred to the parent's globally strictly positive power efficiency class.
The new nonnegative ideal gate and that distinction are frozen in the protocol.

The [theory](../../../../successors/momentum-admission-v1/reference.md) derives
this result from feasible complete cone extrema and monotonicity of ideal power
in positive thrust. It is stronger than checking observed points or selecting
an interpolant. The ideal axial-disk assumption is motivated by NASA's
[momentum analysis](https://www.grc.nasa.gov/www/k-12/airplane/propanl.html),
read2026-11-19;the nondimensional gate and quantifier proofs are derived here.
Passing it is a necessary ideal-model consistency result,not a realized propeller.

| Shape | Cohort | Queries | Incompatible | Compatible | Exists pair | Every T has P | Every pair |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LIPSCHITZ | LOW | 72 | 45 | 27 | 27 | 27 | 1 |
| LIPSCHITZ | HIGH | 72 | 40 | 32 | 32 | 32 | 9 |
| LIPSCHITZ | POOLED | 72 | 67 | 5 | 5 | 5 | 0 |
| NONINCREASING_LIPSCHITZ | LOW | 72 | 49 | 23 | 23 | 23 | 15 |
| NONINCREASING_LIPSCHITZ | HIGH | 72 | 46 | 26 | 26 | 26 | 19 |
| NONINCREASING_LIPSCHITZ | POOLED | 72 | 70 | 2 | 2 | 2 | 0 |

These are authored regularity/error hypotheses on the same six exposed UIUC
sweeps and106signed rows. Printing boxes are not instrument uncertainty;LOW/HIGH
and pooling do not establish specimen identity or causal RPM/material effects.
Coordinate uncertainty and empirical calibration remain absent.

For each compatible query,four feasible extremal function pairs were checked.
The minimum constant upward CP discrepancy is bracketed within2^-40 by a strict
rational-point violation below and a whole-support certificate above. A constant
increase preserves the existing slope and shape constraints. Its maximum source-
admitted size is the exact minimum gap between the original power function and
the upper power envelope. This tests a specific repair class,not every possible
repair and not a hardware power requirement.

| Fixed T | Fixed P | Jobs | Gate passes | Gate violates | Constant repair admitted | Constant repair exceeds source bounds |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| T_lo | P_hi | 115 | 115 | 0 | 115 | 0 |
| T_hi | P_hi | 115 | 115 | 0 | 115 | 0 |
| T_lo | P_lo | 115 | 86 | 29 | 99 | 16 |
| T_hi | P_lo | 115 | 44 | 71 | 72 | 43 |

Of460pairs,360already pass and100violate. Among those100,41admit a uniform
repair within the source class and59do not. No repair comparison is numerically
unresolved. The401admitted-repair total includes360zero shifts. Failure of a
constant repair does not contradict the feasible upper power envelope:changing
to that envelope is generally a nonuniform change and passes for every admitted T.

A worked example is `apcsf_10x7:LIPSCHITZ:LOW`,L=1,epsilon=1/200,using(T_hi,P_lo).
The minimum uniform discrepancy lies in the exact bracket
`[43939716759/1099511627776,5492464595/137438953472]`,or the outward decimal
interval `[0.039962939589,0.039962939591]`. The exact source upper slack is only
101/10000=0.0101. At J=6911/10000 the lower shift still has a strict ideal-power
deficit. Hence no constant shift fits the original source bounds,although P_hi
passes for this same T_hi. The discrepancy concerns dimensionless CP,not watts,
measurement error or a proposed equipment modification.

The primary converts the gate to a cubic inequality on every affine cell and
checks endpoints and enclosed stationary points. The separate audit reconstructs
the cells and proves nonnegativity with exact rational Bernstein coefficients;
it imports no new primary optimizer. All26,589upper-certificate cells and100strict
lower duals pass. Of those lower duals,26use negative power and74use a strict
ideal-power deficit at the bracket's lower shift;these are numerical witnesses,
not disjoint causal classifications of the unshifted functions. Parent source
parsing and cone proofs are accepted by immutable hashes and explicitly reused.
The written physics is shared;neither arithmetic method validates that physics.

The [study](../../../../successors/momentum-admission-v1/results/study.json),
[audit](../../../../successors/momentum-admission-v1/results/audit.json),
[query table](momentum-admission-queries.csv),[corner table](momentum-admission-corners.csv)
and [complete support table](momentum-admission-support.csv) retain every result.
The [owner verification](momentum-admission-verification.json) and
[workspace verification](../../../../../docs/results/2026/11-19/momentum-admission-verification.json)
bind numerical controls,replays,current native checks and preservation evidence.

The gate assumes steady incompressible unbounded axial flow with no swirl. It
uses max(CT,0)only for the ideal load,keeping signed source constraints. At
nonpositive thrust it permits zero power;it does not model windmilling and is
distinct from the parent's strictly positive power efficiency class. No sharp
new efficiency range,physical uncertainty,native component map,aircraft,
installed-system,hardware qualification or operating authority is established.
Source metrology/rights and physical validation remain unresolved. Fresh
installation/source export remain unexecuted while Storage Guard fails;existing
local runtimes are reused without installation or cleanup. The portfolio goal
remains active,and recovered laptop data has not been inspected or merged.
