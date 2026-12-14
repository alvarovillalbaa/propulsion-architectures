# Direct polynomial evaluation of the blade joint-scatter certificates

The [1.0.0 replay attempt](../blade-joint-scatter-v1/results/isolated-replay-timeout.json)
reached its time limit on the 1,792 N·m/rad spring. This successor keeps
the same five springs, three material allowances, adverse corners,
continuous common-rigidity and speed domains, and subdivision rule.
It changes the computation of the exact modal residual and emits an
exclusive file for each spring before assembling the result.

With fixed trial curvature and root angle, the residual curvature and
root-angle component are affine in effective spring stiffness and squared
speed. Their weighted squares are integrated once. Multiplying the dual
norm squared by effective spring stiffness absorbs the root norm's
division by stiffness. Its speed coefficients are polynomials of degree
three, two and one in stiffness. The previous method recovered the same
coefficients by repeated exact integration and interpolation. The trial
vectors and acceptance inequalities are inherited.

Run `python3.12 -B run_direct.py seal` once, then enter the emitted pin as
`--freeze-sha256` for `begin` and each `spring --index N` with indices 0–4.
`assemble` combines the five parts in the registered order. `controls`
compares the two exact evaluators on the pinned trials. `audit --study-sha256
HASH` checks the assembled result using local coordinate integrals. Run
`compare` with both result pins once the parent capture exists.
