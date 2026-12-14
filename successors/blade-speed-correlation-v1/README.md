# Absolute shaft-speed uncertainty and pairwise mismatch

The [reading budget study](../blade-reading-budget-v1/README.md)
provides six fixed reversal triples at matched speed, including their
middle-blade parameters. Keep those triples, the common bending scales
and gain models. Each blade speed lies in the same absolute band,
clipped to the modeled 0–3,000 rpm domain. Independently cap the
maximum distance between any two speeds.

For either adjacent comparison, fix the intended higher-frequency
blade's speed at $n$. Monotonicity puts the intended lower-frequency
blade at $\min(n+d,n_{\mathrm{band,max}})$, where $d$ is the
pairwise cap. The remaining blade can share either speed. Thus the
global worst margin is the lesser of the minima of the two adverse
gap functions over the same $n$ band. The worst gaps can occur
at different speed assignments. Divide the signed margin by two
for the additive reading halfwidth. Strict order needs a strictly
smaller nonnegative halfwidth. As in the preceding study, the
shared-gain arm evaluates the signed gap at the lowest common
gain. A nonpositive gap at that admissible gain rules out strict
order regardless of the other gain values.

For a fixed blade the first eigenvalue is the infimum of affine,
nondecreasing Rayleigh quotients in squared speed. Its square root
is also concave and nondecreasing. With $x=n^2$, the adverse low
blade's squared speed is the minimum of the band cap squared and
$x+2d\sqrt{x}+d^2$, also concave and nondecreasing. Use a chord
of lower frequency endpoints for the high blade. Bound the low
blade above using an external left secant or external right secant
when available. Each line is a valid bound on the whole segment.
The minimum of the maximum of the two resulting margin lines is
attained at an endpoint or their intersection. Point evaluations
give the other side of the minimum-gap enclosure.

Refine only the weakest certified segment. Preserve complete covers,
all modal certificates and any brackets that miss the registered
width. The independent audit reconstructs the continuous beam forms
and checks the envelopes. The results describe authored elastic
models and admitted speed bands. Actual bearing and root behavior,
speed coherence, and sensor errors remain to be measured.
