# Closing the shared-pitch speed allowance

The [initial shared-pitch calculation](../hunter-shared-pitch-v1/README.md)
finds that the active limit at the printed speeds is the
20° chord through 4,513, 6,016 and 6,983 rpm. This version
uses that observation to close the same speed-window question.
The first calculation remains intact.

The higher-frequency endpoint's interpolation weight grows
with the middle squared speed and falls as either endpoint
speed increases. The minimum weight therefore occurs with
the first and last speeds raised by 0.5 rpm and the middle
speed lowered by 0.5 rpm. Lowering the two squared reading
bounds and raising the middle upper reading bound by the
same allowance reduces their gap by twice that allowance.
This yields a lower bound over every permitted choice of
the observed speeds.

Construct a shared-pitch shape with those three shifted
speeds and all other printed speeds. The fit uses lower
rational sine bounds so the witness also satisfies the
inequalities with the exact angles. Matching the robust
chord bound proves the minimum for the declared shared
shape constraints. The witness represents squared-frequency
curves on the knot grid. It does not infer a blade's
stiffness, connection behavior or true reading errors.
