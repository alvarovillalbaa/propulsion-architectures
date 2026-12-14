# First-flap reversal with shared and independent calibration gains

The earlier finite-resolution study assumed independent additive
errors on the three measured frequencies. This successor retains
those errors and adds ±50 ppm gain error plus an arbitrary common
additive offset. The offset cancels in every comparison.

Let the true reversed frequencies be low, middle and high. A common
gain reduces the guaranteed positive adjacent differences by at
most its lower gain factor. When the gains can vary independently,
the worst adjacent comparison uses the lower gain on the higher
frequency and the upper gain on the lower frequency.

Write the lower and upper gain factors as `a` and `b`, and the
independent additive half-width as `e`. In the independent arm
the allowable middle frequency must exceed `(b*low+2*e)/a` and
stay below `(a*high-2*e)/b`. This open interval exists exactly
when `a²*high-b²*low > 4*e`. The two adjacent corner checks
then prove that the continuous range of attainable middle modes
intersects it. The shared arm uses the corresponding adjacent
and sum-of-adjacent bounds for a single common gain.

The lower certificate encloses the best outer comparison over
the full common speed and rigidity domains. It combines the
inherited squared-mode gap with rational square-root bounds
for the sum of the two extremal frequencies. A different solver
reconstructs the modal integrals and checks the attaining point
and every rectangle. No new specimen measurements are used.

Run `run_calibration.py seal`, then use the method digest for
`capture`. Both digests are required for `replay` and `audit`.
