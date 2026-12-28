# First-flap reversal under independent speed mismatch

The [calibration study](../blade-clock-calibration-v1/README.md)
gives six attaining settings with one exact speed for all three
profiles. At each setting this study holds the nominal speed,
common bending scale and permitted material and root scatter
fixed. Each blade can realize any speed within a common
half-width of the nominal value, clipped to 0–3,000 rpm.
At the inherited endpoint setpoints this gives a one-sided band.

The first squared eigenfrequency is monotone in bending
rigidity, root stiffness and squared rotational speed by the
minimum Rayleigh quotient and the nonnegative quadratic forms.
Therefore the best high outboard frequency uses its stiffest
blade, and the best low complement uses its most compliant
blade. For a fixed middle blade, the adverse adjacent
comparisons use the lower speed on the intended high
frequency and the upper speed on the intended low frequency.
The same middle blade must satisfy both.

Write A for outboard, B for uniform and C for complement.
For each adjacent comparison the signed margin is
l times the higher intended frequency minus u times the lower
intended frequency. In the shared-gain arm l and u both equal
the smallest gain. In the independent arm they equal the
smallest and largest gains. Both margins must strictly exceed
twice the additive error. If both succeed, then
l² A at low speed minus u² C at high speed exceeds
2e(l+u) plus lu times the middle frequency rise across the
speed band. The last term is nonnegative, giving a quick
exclusion test.

A second exclusion test tiles the middle blade's admitted
elastic parameter box. Frequency monotonicity at each speed
makes the soft corner most favorable to the first gap and the
stiff corner most favorable to the second. A tile is excluded
when either best-case gap fails. A point satisfying the two
worst-case gaps gives a fixed robust witness. Native exact
Ritz and residual bounds supply the frequency intervals.
The audit independently reconstructs the modal integrals
and checks the complete final cover or the outer exclusion.

Run run_mismatch.py with seal, then capture with the printed
freeze digest. Pass both digests for replay and audit.
The model leaves instrument repeatability, speed matching in
actual tests and loaded joint stiffness unmeasured.
