# All-future homogeneous transient energy

The first complete study and separate audit certify uniform exponential
energy decay for 187 of 204 fixed-spin operator/parameter families in the
authored Kelvin beam. The other 17 contain alpha=tau=0; their undamped member
conserves nonzero energy and refutes a uniform contraction below one.
This is a contraction obstruction, not instability or failure of every
positive-damping member.

All 26 source views and 12 parameter rectangles remain, giving 312 projected
view roles: 286 with uniform decay and 26 undamped-member obstructions.
Three initial-energy fractions produce 936 target roles, with 858 sufficient
all-future horizons and 78 obstructions. For every nonzero initial energy
and every real time t>=T, the total homogeneous transient energy is strictly
below the specified fraction of its initial value. Zero energy stays zero.

## Sufficient model horizons

Each range below encloses the smallest and largest **sufficient** horizon
across the 17 source operators for that rectangle. It is not an uncertainty
interval or a range of actual minimum settling times. Model seconds follow
the authored SI coefficients and are not calibrated physical rotor times.

Mass cards A0/A1/A2/A3 mean alpha in 0/[0.1,1]/[1,10]/[10,100] per second.
Material cards V0/V1/V2 mean tau in 0/[1e-5,1e-3]/[1e-3,1e-2] seconds.
These are the unchanged hypothetical source rectangles.

| Mass | Material | Energy 2^-1: horizon range s | Energy 2^-10: horizon range s | Energy 2^-20: horizon range s |
| --- | --- | --- | --- | --- |
| A0 | V0 | no uniform contraction | no uniform contraction | no uniform contraction |
| A0 | V1 | [8.790801, 6151.113871] | [48.349408, 33831.126286] | [92.303416, 64586.695637] |
| A0 | V2 | [0.100618, 61.694746] | [0.553401, 339.321099] | [1.056494, 647.794825] |
| A1 | V0 | [20.002755, 20.206125] | [110.015155, 111.133687] | [210.028933, 212.164311] |
| A1 | V1 | [6.108620, 20.142305] | [33.597412, 110.782677] | [64.140514, 211.494202] |
| A1 | V2 | [0.100241, 15.308714] | [0.551329, 84.197927] | [1.052538, 160.741496] |
| A2 | V0 | [2.002823, 2.482918] | [11.015529, 13.656044] | [21.029647, 26.070629] |
| A2 | V1 | [1.633008, 2.483267] | [8.981547, 13.657969] | [17.146590, 26.074303] |
| A2 | V2 | [0.096995, 2.429935] | [0.533477, 13.364639] | [1.018457, 25.514310] |
| A3 | V0 | [0.203503, 6.980701] | [1.119267, 25.690077] | [2.136783, 45.019740] |
| A3 | V1 | [0.200052, 6.982201] | [1.100287, 25.696577] | [2.100549, 45.032240] |
| A3 | V2 | [0.074551, 6.995701] | [0.410034, 25.755077] | [0.782794, 45.144740] |

The bound need not improve monotonically as an entire damping rectangle
changes: its lower dissipation and upper Lyapunov cost both matter. These
tables do not establish physical optimal damping or a material ranking.

## What is certified

The [derivation](../../../../successors/transient-energy-v1/reference.md)
uses E=(M(v,v)+K(u,u))/2 and
F=E+epsilon*(Re M(u,v)+C(u,u)/2). Its differentiated cross term cancels
viscosity without assuming commuting operators. Source form bounds give
uniform lower velocity dissipation and upper displacement cost throughout
each rectangle. This yields E(t)<=P exp(-r t) E(0), together with energy
nonincrease in the model.

For each target, exact rational inequalities select the least sufficient
horizon among three registered mixing choices. No logarithm approximation,
time grid, finite-mode simulation or sharp semigroup optimization is used.
Of 561 selected family/target choices, 555 choose mix 1/2 and three each
choose 1/4 and 1/8. The full 561 Lyapunov witnesses retain all 1,683
candidate horizons. Tighter targets strictly increase selected horizons.

The separate reader reopens 17 centrifugal bounds using exact cubic
Simpson/Fubini integration, checks distinct source roots at 112-bit precision,
and reconstructs every coefficient, candidate horizon and all 936 view-target
joins. It imports no primary kernel, source or study. The written theory,
source data, Fraction and strict record I/O are shared; this is not
independent human or formal-proof review.

## Verification and preservation

First capture/audit and both complete Python 3.11.16/3.12.14 replays agree
exactly. Thirty-two controls pass per interpreter. Thirty-two actual complete
scientific reconstructions refuse altered roots, form bounds, Lyapunov
coefficients, horizon arithmetic, source joins, units and unsupported claims.
Ten derived FND artifacts pass with 30 generic and three source-graph refusals.
Four exact CSV tables preserve all 1,718 rows and 22,573 cells.

All nine native commands pass: 28 unit tests per runtime, 3,536 original
attempts/ledgers, 30,400 independent Decimal intervals and 45 FND envelopes.
The original main remains 2,240 conditional and 1,024 infeasible cases.
All 1,872 Kelvin rows, 5,616 decisions, source domains, numerical comparison
discrepancies, failures and first outcomes remain. The
[workspace receipt](../../../../../docs/results/2026/11-22/transient-energy-verification.json)
checks prior file identities and the other 23 repository states.

Scientific identities:

- Freeze: 09ea546202d37fcc26f7c3e1a0b6f4aa361244ce5a23a2811f39644a291d1ae1
- Study: 25055991f0a8b5b3ecff41924a9da0eac7336c817d2f13b936124972f8ab8f4e
- Audit: 7989cc1bb891df2213b820cf5fad966e03a0374762924764b30a5d1c5353ca5e

## Remaining gaps

The result concerns homogeneous energy, or the difference between two
identically forced solutions with the same actual parameter pair. It does
not supply the initial difference energy for a forcing-onset problem or
normalize against its periodic response. Energy fractions are distinct from
displacement-amplitude fractions and all earlier steady-error budgets.

Physical material damping, actual initial state, forced-response timing,
pointwise stress/fatigue, spinup, aerodynamic/gyroscopic coupling, shear,
rotary inertia and physical rotor qualification remain open. Storage Guard
failed near 3.0 GiB free versus 34 GiB required; no installation, fresh
environment/export, source-tree copy or reserve exception was used. No
publication, native/consumer admission, hardware authority or recovered-laptop
merge was performed. See the [owner receipt](transient-energy-verification.json).
