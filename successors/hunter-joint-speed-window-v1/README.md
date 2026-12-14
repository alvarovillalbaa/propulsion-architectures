# Joint curvature with independent speed display allowances

The [Hunter joint shape study](../hunter-joint-mode-curvature-v1/README.md)
uses original frequencies at fixed printed speeds. This successor
lets each native observation independently move up to 0.5 rpm,
with a 0.005 Hz frequency allowance. The first squared mode and
the sum of the first two squared modes must remain concave in
squared rotor speed, and the second mode stays above the first.
[Hunter's NASA technical note](https://ntrs.nasa.gov/citations/19710003548)

The printed-speed optimum is attainable inside the speed windows.
It supplies a lower bound on the normalization parameter `q` for
any improving fit. From observed squared values at this `q`,
chords give lower bounds at intermediate speeds and extended
secants give upper bounds outside their defining pair. Applying
these rules to the first mode supplies trace bounds at the native
second-mode readings. The same rules then give trace bounds at
the other speeds.

For three ordered squared speeds, the middle interpolation
weight lies in `[a,b]`. If the end-ordinate difference is bounded
by `[L,U]`, the chord ordinate is at least the chord at `a` minus
`(b-a)*max(0,-L)`. It is also at least the chord at `b` minus
`(b-a)*max(0,U)`. These are linear necessary inequalities. An
exact dual for the relaxation gives a lower bound on the frequency
discrepancy across the entire speed box. A feasible shape at a
single admitted set of speeds supplies the upper bound. The two
bounds enclose the optimum even if the endpoint search misses a
better witness.

The audit independently evaluates literal speed corners and checks
the positive dual terms and attainable curve. The result concerns
one historical blade and the stated modal assumptions. Calibration,
mode identification and a physical support model remain open.
