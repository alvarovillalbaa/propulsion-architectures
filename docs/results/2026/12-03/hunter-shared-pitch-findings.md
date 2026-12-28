# Shared-pitch constraints on the Hunter blade's first bending mode

With independent **±0.5 rpm** speed allowances, the exact
minimum extra allowance for the shared-pitch shape rounds
to **14.236523 Hz²**. The quantity is an additive
extension in squared-frequency units beyond each squared
**±0.005 Hz** display interval. A lower bound and an
attaining curve give the same exact value.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548) ·
[Exact speed-window closure](../../../../successors/hunter-shared-pitch-v1.1/results/study.json)

| First-mode comparison | Minimum extra allowance (Hz²) |
|---|---:|
| Printed speeds, separate curves by pitch | 15.890606 |
| Printed speeds, shared stationary value | 15.890606 |
| Printed speeds, also constrained across angles using upper sine bounds | 15.890606 |
| Independent speed allowances, shared-pitch constraints | 14.236523 |

The three 20° readings at 4,513, 6,016 and 6,983 rpm
determine the lower bound. Their squared-frequency chord
lies above the permitted middle value. The smallest
discrepancy occurs with the two outer speeds 0.5 rpm
higher and the middle speed 0.5 rpm lower. The attaining
first-mode curves use those three placements and the
printed speeds for the other measurements. They share
a stationary ordinate and satisfy the angular inequalities
with rational sine bounds rounded downward.
[Printed-speed fits](../../../../successors/hunter-shared-pitch-v1/results/study.json) ·
[Method](../../../../successors/hunter-shared-pitch-v1.1/README.md)

The audit reconstructed 844 shape and observation constraints,
checked both directions of the trigonometric enclosures,
and verified all eight speed corners of the active chord.
Both frozen studies replayed byte for byte in a Gitless
stage with networking disabled. The native AE-03 unit
tests, ledger checks, analysis and v1 and v2 source
replays also passed.
[Verification](hunter-shared-pitch-verification.json)

The certificate uses 14 measured first-mode observations.
The nine second-mode measurements and two computed
stationary values remain in the source roster. The
attaining curves establish feasibility of the shared
shape constraints under the display allowances. Actual
tachometer errors, mount behavior and blade parameters
remain unverified.
