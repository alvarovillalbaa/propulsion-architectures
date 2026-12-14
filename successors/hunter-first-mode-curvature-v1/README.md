# A concavity test for the lowest rotating-blade frequency

The [Hunter benchmark](../hunter-twisted-blade-v1/README.md) uses a
symmetric stiffness form affine in squared spin speed at fixed pitch,
with a fixed mass form and boundary conditions. The lowest squared
frequency is the infimum of mass-normalized Rayleigh quotients.
Each quotient at fixed displacement is affine in squared spin speed.
Their infimum is concave. The argument allows either sign of the
spin-dependent form and arbitrary fixed rigidity and mass profiles.
It assumes the measured first branch is the lowest one in the
model's displacement space.

Write the plotted coordinates as squared rpm and squared Hz.
At each speed the squared-frequency curve must lie on or above every
chord between two other values spanning that speed. The solver
allows the observed speeds and frequencies to vary independently
within their declared display windows. Within each triplet the chord
between the lower frequency limits is smallest at the highest two
outer speeds and the lowest middle speed. This follows because
the end frequencies are increasing and the interpolation weight
on the right point increases with middle speed and decreases
with either outer speed.

For chord ordinate W at those favorable speeds and middle upper
squared frequency U, the variable q = ((1−e)/(1+e))² must satisfy
q W ≤ U. Here e is the maximum relative discrepancy between the
curve and a frequency admitted by the reading window. We take
the smallest U/W from all triples, capped at one, then choose
the favorable speeds for the limiting triple. The upper hull of
the lower ordinates q(f−d)² provides the least concave majorant.
The ordinates are normalized by (1+e)². A single witness must pass
all frequency and speed bounds. This makes the exclusion and the
attaining curve an exact two-sided certificate, with rational q.

For a speed-only explanation, set q to one and allow the same
frequency display window. For a limiting triple with printed
speeds a, b and c, its favorable interpolation weight at speed
halfwidth h is

```text
((a+b)(b−a−2h)) / ((c−a)(c+a+2h)).
```

Solving the chord equality gives a rational halfwidth. The audit
checks the limiting chord and the concavity and bounds of the
complete speed-frequency witness directly. At the reported floor all
speed intervals remain ordered and disjoint. The second ordered
frequency has no individual concavity guarantee from this argument.
