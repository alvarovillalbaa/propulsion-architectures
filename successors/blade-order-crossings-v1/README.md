# First-flap crossings along three fixed root-joint paths

The [joint-scatter study](../../docs/results/2026/11-28/blade-joint-scatter-findings.md)
found three strict reversals during rotation, with stationary order at
the same material and joint allowance. At the exact common rigidity
factor of each witness, hold the two adverse parameter corners fixed
for each adjacent profile pair. Track the signed first-flap gap across
0–3,000 rpm, including speeds above the witness. The two adjacent
pairs have separate adverse corners. Their gaps do not describe one
simultaneous three-blade assembly.

Partition the speed domain into closed dyadic intervals. A signed
Temple–Kato gap proven at both outward squared-speed endpoints holds
throughout the interval by concavity of the bound, using the same
fixed trial functions within each interval. Bisect inconclusive
intervals to at most one rpm and keep every unresolved cell.
[Inherited joint-scatter bound](../blade-joint-scatter-v1/README.md) ·
[Form inequality](https://arxiv.org/abs/math/0511408)

For each connected group of inconclusive cells, opposite signs at
the group endpoints imply at least one zero by continuity. A first
squared frequency is the infimum of Rayleigh quotients affine in
$z=\mathrm{rpm}^2$, so it is concave in $z$. A secant strictly to
the left of the group bounds every interior slope from above and a
secant to the right bounds it from below. Enclose these two slopes
with exact spectral intervals at four speeds. The difference of the
two slope intervals can certify strict monotonicity of the signed
gap through the group. With opposite endpoint signs, such a group
contains exactly one crossing. A failed sign or slope certificate
remains inconclusive.

This is a continuation of three selected model witnesses. The speed
intervals describe the continuous prestressed beam with the registered
root spring and material parameters. The study does not estimate an
empirical crossing distribution, forced response or stability margin.
It does not assign a physical operating range.

From this directory run `python3.12 -B run_crossings.py seal`, then
`capture --freeze-sha256 PIN` on the same script. Run `replay` or
`audit` with both `--freeze-sha256 PIN` and `--study-sha256 HASH`.
