# Exact polynomial evaluation for blade joint stiffness

The isolated 1.0.0 run completed four nominal springs and exhausted the
1,800-second worker limit at 1,792 N·m/rad. The 1.0.1 protocol preserves the
five nominal springs, material allowances of 0%, ±0.1%, and ±0.2%, common
rigidity factor from 0.9 to 1.1, and speed from 0 to 3,000 rpm. It opens a
separate first-capture file for each spring under the new freeze.
[Replay timeout](../../../../successors/blade-joint-scatter-v1/results/isolated-replay-timeout.json) ·
[Protocol and reproduction](../../../../successors/blade-joint-scatter-v1.0.1/README.md)

For a fixed mode trial, write its curvature residual as $X+sY+kZ$ and
its root-angle residual as $r_0+sr_1+kr_2$. Here $s>0$ is effective spring
stiffness and $k$ is scaled squared speed. The squared residual dual norm
is the integral of the squared curvature term plus the squared root-angle
term divided by $s$. Multiplying by $s$ gives the exact coefficients of
$1$, $k$, and $k^2$.

$$
\begin{aligned}
q_0(s)&=s\langle X+sY,X+sY\rangle+(r_0+sr_1)^2,\\
q_1(s)&=2s\langle X+sY,Z\rangle+2(r_0+sr_1)r_2,\\
q_2(s)&=s\langle Z,Z\rangle+r_2^2.
\end{aligned}
$$

The direct evaluator integrates the component products once with rational
arithmetic. Each subsequent stiffness evaluates $q_0,q_1,q_2$ as
polynomials of degrees at most three, two and one, then divides by $s$.
The trial generator, subdivision and acceptance inequalities follow the
first protocol.

All 150 comparisons at stationary and rotating trials matched both the
original integral and the interpolated result exactly. Python 3.12.14
ran the initial check. Python 3.11.16 reproduced its output in a temporary
Gitless source export with an audit hook that refused network access,
original workspace reads, file writes and subprocesses. The local CPU
measurement for 24 trial-family constructions at 1,792 N·m/rad was
3.21024 seconds with repeated integration and 1.53226 seconds with
direct construction. This sample measures the residual-family
construction step.
[Exact comparisons](../../../../successors/blade-joint-scatter-v1.0.1/results/controls-export.json) ·
[Timing and sample](../../../../successors/blade-joint-scatter-v1.0.1/results/evaluation-benchmark.json)

The 1.0.1 capture completed all five springs. The 1,792 N·m/rad job used
772.58 seconds of user CPU and 14 minutes 49.82 seconds of wall time in the
local run. There is exact agreement with the audited 1.0.0 capture on
every scientific result field for all 15 cases, including each search
decision, certificate and witness. The isolated Python 3.11.16 replay
matched all five spring files byte for byte. For 1,792 N·m/rad, the
isolated run started while the local capture was still in progress. Its
expected spring file was constructed from the pinned 1.0.0 result and
then checked against the completed 1.0.1 file.
[Assembled result](../../../../successors/blade-joint-scatter-v1.0.1/results/study.json) ·
[Full result comparison](../../../../successors/blade-joint-scatter-v1.0.1/results/comparison-with-1.0.0.json) ·
[Replay verification receipt](blade-joint-direct-verification.json)
