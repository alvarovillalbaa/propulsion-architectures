# Finite forcing windows inherit the beam conclusions

Version `ae03/finite-cycle/1.0.0`,2026-11-21. The
[derivation](../../../../successors/finite-cycle-v1/derivation.md),
[protocol](../../../../successors/finite-cycle-v1/protocol.json),
[study](../../../../successors/finite-cycle-v1/results/study.json),
[audit](../../../../successors/finite-cycle-v1/results/audit.json) and
[verification](finite-cycle-verification.json) retain the complete cohort.

The former long-time RMSresult now has a finite-window convergence certificate
in the same undamped fixed-spin beam. Within the parent's declared1Dsource
domain, all72resolved budget conclusions already hold from **one complete
forcing cycle and every later integer cycle count**: **8certificates and
64refutations**. These are classifications within the authored model, not72
successful designs or observed rotor tolerances. No new beam solve, material
fit, damping coefficient, forcing spectrum or physical measurement is supplied.

Across the complete cohort, all116resolved parent conclusions obtain sufficient
integer horizons:114from one cycle,one from two,and one from eight. Both
above-one thresholds belong to the already outside-declared-domain
`outside_small_deformation` source card. Their mathematical certificates do
not promote that card into physical applicability. The10unresolved parent
budget roles retain no finite threshold from this enclosure.

## What is bounded over finite time

Let g solve(K-nu^2M)g=q,y0 solve Ky0=q and
P=||g-y0||_K/||y0||_K,S=nu||g||_M/||y0||_K. With zero incremental initial
state, the homogeneous component persists without damping. The parent proved
the long-time relative mean-square identity L^2=P^2+S^2. For the finite window
from onset T_N=2*pi*N/nu,Npositive integer, the new local theorem is

    |R_N^2-L^2| <= C/N,
    C=[P*S/2+4*alpha*P^2/(1-alpha^2)]/(2*pi),
    alpha=nu/sqrt(lambda1)<1.

Here R_N^2is the integral of squared Kenergy error divided by the integral of
the squared quasi-static sine signal over that window. The denominator is
exactly T_N*||y0||_K^2/2,not an instantaneous sine norm at its zeros. The bound
uses accepted source norms and a continuum first-frequency lower bound. It
does not substitute finite Ritz modes for the continuum spectrum.

The proof integrates each modal sine product exactly over whole forcing cycles,
then applies Cauchy-Schwarz and the spectral gap. A phase cancellation supplies
the factor alpha in the cross term. It proves a convergence rate for every
positive integer N; the six displayed windows are not the entire theorem.
Accepted parent enclosures remain inputs. Source residuals,mass norms and
older continuum proofs are not globally rerun or counted as new confirmation.

An authored one-mode control with natural/forcing frequency ratio5/4 has its
finite mean below the limit at N=1,equal at N=2,and above at N=3. Actual finite
RMSis therefore not assumed monotone or always above/below the limit. The
computed nested bounds are sufficient enclosures, not exact transient traces.

## Every role, including missing and excluded inputs

All26views,156queries and468old budget roles expand over N=1,2,5,10,100,1000:
**936windows,2808budget roles and468threshold roles**. Of42conditional
queries,24retain the old declared1Dsource-domain label and18remain outside it.
Repeated windows and budgets reuse the same source cases; they are not
independent experimental replicates or population detection probabilities.
Every source label is copied unchanged. The252conditional windows have these
aggregated decisions across the three authored1/5/10%RMSbudgets:

| Whole forcing cycles | Certified | Refuted | Unresolved |
| --- | ---: | ---: | ---: |
| 1 | 14 | 100 | 12 |
| 2 | 14 | 101 | 11 |
| 5 | 14 | 101 | 11 |
| 10 | 14 | 102 | 10 |
| 100 | 14 | 102 | 10 |
| 1000 | 14 | 102 | 10 |

Across all2808roles,84certify,608refute and64remain unresolved. The remaining
2052roles preserve504not-below-certified-first-mode,216missing-NASApattern,
324zero-aerodynamic-denominator and1008zero-sine-frequency undefined labels.
Exactly zero sine frequency gives0/0relative RMSand no budget pass. Neither
missing loads nor an unqualified high-frequency extension become numerical zeros.

The two larger sufficient thresholds are:

| Source case | RPM | Forcing order | Budget | Sufficient cycles | Model duration, approximately |
| --- | ---: | ---: | ---: | ---: | ---: |
| outside_small_deformation | 3000 | 0.1/rev | 1% | 2 | 0.4s |
| outside_small_deformation | 1500 | 0.1/rev | 5% | 8 | 3.2s |

Both remain outside the declared1Ddomain. The threshold and its preceding
positive integer are checked with exact inequalities. The guarantee applies
to every later integer cycle count. These are the smallest integers justified
by the registered conservative enclosure, not actual minimum observation times
or physical operation limits. The10parent interval gaps never gain thresholds
merely by taking more cycles.

For the first parent-ordered admitted query,uniform1500rpm at0.1/rev,the
one-cycle model window is approximately0.4s and the finite relative RMS lies
within the outward display **[0.065651,0.066058]**. It refutes1%and5%and
certifies10%. This is a descriptive exposed-case illustration. Exact rational
time/error intervals,all six windows and all three budgets are in the proof;
printed decimals are not new numerical inputs or measured blade errors.

## Clock, arithmetic and complete readback

The old rational pi_token defining its authored spin/forcing operator is
preserved exactly. A whole cycle of mathematical sin(nu*t) uses true pi. New
time endpoints therefore use certified alternating-series bounds for true pi,
without silently changing nu^2or substituting exact RPM-period cancellation.
This distinction is a model-clock calculation, not physical clock calibration.

Primary isqrt and atan(1/2)+atan(1/3) arithmetic is checked by separate integer
Newton roots and a Machin pi formula. Closed-form ceil/floor horizon thresholds
are checked by independent integer doubling/bisection. All936windows,
2808squared-endpoint decisions and468threshold roles are rebuilt. Decisions
use exact rational squares; rounded root displays do not control equality cases.
Shared Fraction,source IO,accepted norms and written theory remain explicit.
No separate arithmetic library,formal proof assistant or human review is claimed.

Six CSVtables retain **4520rows/40726cells**:
[views](finite-cycle-views.csv),[queries](finite-cycle-queries.csv.gz),
[windows](finite-cycle-windows.csv.gz),[decisions](finite-cycle-decisions.csv.gz),
[thresholds](finite-cycle-thresholds.csv.gz) and[groups](finite-cycle-groups.csv).
The [analysis](finite-cycle-analysis.json) binds canonical and compressed bytes
separately. All inputs/outcomes were exposed before local freeze; no protected
confirmation or external preregistration is claimed.

Twenty-four controls per interpreter and four exact study/audit replays pass
Python3.11.16/3.12.14. Sixteen whole-report scientific corruptions are refused,
including a coherently understated registered coefficient with recomputed
windows,decisions,thresholds and summaries. Six derived FND-01 envelopes pass
18generic and three source-binding refusals. FND checks structure/provenance,
not physical truth. Both-runtime complete CSVreadbacks pass.

Nine native commands preserve28units per interpreter,272pilot/3264main slots,
3536sizing ledgers,30400Decimal diagnostics and45FNDrecords. The unsupported
2%buffer hypothesis and empirical SAFinconclusiveness remain unchanged. Native
accounting does not validate the beam. The
[workspace closure](../../../../../docs/results/2026/11-21/finite-cycle-verification.json)
requires2174old owner files unchanged by hash,bytes and nanosecond timestamp,
11frozen files intact,23sibling statuses and96Gitidentity fields unchanged.
Only the owner README and two workspace navigation files may change among
older bound files. No Gitpublication or integration is implied.

Physical geometry/material/support,forcing,initial-state and damping evidence
remain prerequisites for a prospective rotor comparison. Arbitrary shifted or
noninteger windows,spinup,stress,material life,aeroelasticity and native/consumer
admission remain unestablished. There is no empirical acquisition,measurement,
hardware,operation,publication or recovered-laptop merge. Storage Guard blocks
fresh source export/install;existing runtimes are reused. The portfolio stays active.
