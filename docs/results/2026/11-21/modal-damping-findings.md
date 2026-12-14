# Uniform harmonic error under mass-proportional damping

2026-11-21 · `ae03/modal-damping/1.0.0` · authored damping sensitivity.

Adding hypothetical viscous damping can increase the error of a static beam
approximation through phase lag. The [study](../../../../successors/modal-damping-v1/results/study.json)
and [separate audit](../../../../successors/modal-damping-v1/results/audit.json)
bound that effect over complete rate intervals in the unchanged fixed radial
beam. They retain all 26 views, 17 operator/speed pairs, six inherited forcing
orders, 624 query/card roles and 1,872 budget roles. No new beam or eigenvalue
solve, damping measurement or source-domain reclassification occurs.

| Authored rate alpha (1/s) | Robust all-rate certificates | Every-rate uniform refutations | Some-rate uniform refutations | Unresolved | Not below first mode |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 264 | 101 | 0 | 1 | 102 |
| [0.1, 1] | 264 | 101 | 0 | 1 | 102 |
| [1, 10] | 263 | 101 | 0 | 2 | 102 |
| [10, 100] | 245 | 101 | 19 | 1 | 102 |

The highest interval loses 19 certificates relative to the unchanged zero-rate
model: ten inside the source's declared 1D domain, seven outside that domain
and two in its published numerical benchmark. Eighteen become some-rate uniform
refutations; the remaining benchmark role becomes unresolved. One formerly
unresolved outside-domain role becomes the group's nineteenth some-rate
refutation. Thus 245 of the old 264 certificates remain robust, 18 become
some-rate refutations and one becomes unresolved. The single extra unresolved
role at [1,10] is outside the declared source domain.
Counts from outside-domain and benchmark roles do
not establish physical applicability. Overlapping interval endpoints and
repeated source views are not independent trials or capacity additions.

For the 156 source frequency queries, every positive rate increases the uniform
static-approximation error in 40, decreases it in eight and has unresolved sign
in three. There are 71 exact static-frequency identities and 34 unavailable
non-subcritical queries. Inside the declared 1D domain alone, the corresponding
counts are 25 increases, five decreases, 40 identities and 20 unavailable queries.
No actual inherited aerodynamic load's error is identified by these norms.

## A matched numerical example

The inherited `uniform` geometry card at 1,500 rpm and 0.1/rev gives these
outward bounds on the worst-load relative error, in percent:

| Rate alpha (1/s) | Lower (%) | Upper (%) |
| --- | ---: | ---: |
| 0 | 0.436237 | 0.494177 |
| [0.1, 1] | 0.437120 | 0.495177 |
| [1, 10] | 0.517134 | 0.585817 |
| [10, 100] | 2.810142 | 3.183025 |

The 1% uniform assertion passes without damping but fails for at least one rate
in the last card. `uniform` identifies the source geometry, not a specified
spatial forcing. A uniform-budget refutation supplies an existential first-mode
load; it does not state that every aerodynamic load fails or that this was
observed in an actual propeller. These rates are invented sensitivity inputs.

## Continuous-rate proof and interpretation

For the inherited mass M and stiffness K, add C=alpha M. A particular alpha is
one common scalar rate for all modes, speeds and forcing frequencies. In a mode
of squared frequency lambda, the error from static equilibrium has squared
multiplier

```text
F(lambda,t,alpha) = (t^2 + alpha^2 t) / ((lambda-t)^2 + alpha^2 t),  t=nu^2.
```

For lambda>t it decreases with lambda, so its sharp uniform K-energy norm is
attained by first-mode forcing. Differentiation in alpha squared has the sign
of lambda-2t. Both extrema over a whole nonnegative rate interval therefore
occur at endpoints, including the flat lambda=2t case. The maximum and minimum
endpoint envelopes decrease with lambda. Their values at the accepted upper
and lower continuum spectral bounds give exact robust-worst and best-rate
squared-error intervals. This endpoint result is a proved property of the
model; a damping grid does not substitute for continuous coverage.

A robust upper below the squared budget certifies every rate and spatial load.
A best-rate lower above it refutes the uniform load assertion at every rate;
otherwise a worst-rate lower can refute it at some rate. Refuting at every
rate allows the offending load to depend on the rate. The derivation and
source context are in the frozen [reference](../../../../successors/modal-damping-v1/reference.md).

Only steady harmonic particular response is considered. Earlier initial-rest,
finite-cycle and shifted-window results remain undamped results at their
original paths. The static zero-frequency identity is not a zero-sine relative
RMS claim. Mass-proportional viscosity is not a measured material law, a
Kelvin-Voigt beam, gyroscopic/aerodynamic coupling or a rotor stability result.
Even positive damping does not admit non-subcritical queries without the
separate spectral analysis that this study explicitly withholds.

## Verification and remaining evidence

The first capture/audit and both complete Python 3.11/3.12 study/audit replays
pass. Thirty-four T1/T2 mathematical/model controls pass per runtime. The audit
uses normalized coordinates rather than the primary dimensional formula and
rebuilds every interval, source/domain label and decision. The zero-rate card
reproduces all 468 exact parent squared intervals/classifications. Existing
continuum/Ritz proof artifacts are reopened in place; no new frequency solve
or correction to the old printed-source/display lineage is claimed. Source,
Fraction and the written theory remain shared; no formal program proof follows.

Three complete [query](modal-damping-queries.csv), [decision](modal-damping-decisions.csv)
and [group](modal-damping-groups.csv) tables retain 2,500 rows and 24,992 cells.
Eighteen full-report alterations are refused after a positive full audit.
Six derived FND-01 artifacts and 18 payload/producer/unit refusals pass.
Nine native commands retain 28 native units per runtime, 272 pilot/3,264 main
attempts, all 3,536 sizing ledgers and 30,400 independent Decimal intervals.
The old buffer-improvement negative, empirical SAF inconclusion, failed source
versions and all other repository outcomes remain unchanged. See the
[owner receipt](modal-damping-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/modal-damping-verification.json).

The first closure attempt caught a reporting error before either final receipt
was created. The first narrative had conflated the high card's 19 total
some-rate refutations with its 19 lost old certificates. Eighteen losses are
refutations and one is unresolved; one old unresolved role supplies the other
refutation. The [retained refusal](../../../../../docs/results/2026/11-21/modal-damping-closure-refusal-01.json)
records the wrong claim and pre-correction document hashes. Frozen science,
outcomes and computed tables did not change. The corrected reader reconciles
all 468 parent-to-new high-card transitions before sealing.

The [NPTEL lecture](https://archive.nptel.ac.in/content/storage2/courses/112101096/Mod%2011/Lect2/11.2_3.html)
was read for phasor context; no damping rate or operating recommendation was
taken from it. Actual material damping, physical forcing/clocks/initial state,
full coupled mechanics and intended-use validation remain necessary before
rotor or downstream consumer interpretation.

Storage Guard failed at 4.8 GiB free versus 34 GiB required. No reserve
exception, install, environment, build, database, worktree, source-tree copy,
new empirical body, hardware, publication or recovered-laptop merge occurred.
Fresh source export/install and physical validation remain open. The full
portfolio goal remains active.
