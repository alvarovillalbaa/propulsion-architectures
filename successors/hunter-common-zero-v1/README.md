# Common measurement zero offsets on the Hunter blade

Use the 14 measured first-mode observations from
[Hunter's Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62).
Apply the same additive speed correction `b` and frequency correction `t`
to all three pitches. Keep the ±0.005 Hz display allowance. Run both
printed speeds and the independent ±0.5 rpm display windows. The two
computed rest values and the nine second-mode frequencies remain in
the archived roster. They supply no first-mode reading constraint.

## Exact calibration tradeoff for concavity at each pitch

For three increasing speeds, the lowest possible chord through the outer
frequency bounds uses the two high outer speeds and the low middle speed.
With a common speed offset, its right interpolation weight increases with
`b` for every triple of positive, ordered speeds. Thus for an absolute
speed allowance `B`, testing `b=-B` gives a necessary bound over the
whole range. A common frequency offset changes the chord excess by
an affine term in `t` because the quadratic term cancels. Multiplying
by the positive squared-speed difference leaves a bilinear numerator.

The inherited 20° chord at 4,513, 6,016 and 6,983 rpm gives a necessary
boundary `t(b)=-(a+q*b)/(c+d*b)`. Its positive segment runs from the
speed-only root to `b=0`. At that boundary, place the active triple at
the favorable endpoints and the remaining readings at their printed
speeds plus the common offset. Check every triple at these placements.
After substituting `t(b)` and clearing its denominator, each inequality
is quadratic in `b`. Exact interval maxima certify the entire witness
family. The least concave majorants then fit the respective reading
windows at all three pitches. Above the speed-only allowance, the
same speed-only witness still fits within the allowed corrections.

## A separate obstruction to a shared blade shape

Use the shared-pitch bound for nonnegative stationary squared frequency
and the 40° angle comparison. The first 0° reading is at a higher speed
than the first 40° reading throughout the corrected windows. Concavity
implies the 0° squared frequency divided by squared speed at the lower
speed is at least its value at the higher speed. The shared-pitch angle
bound therefore requires `L0/s0 - U40/s40 <= sin(40°)`, where the two
frequency bounds and speeds can be chosen favorably in their windows.

For a registered speed-offset box and frequency-offset box, split the
speed axis into exact rational subintervals. Each subinterval has a
necessary lower frequency correction from the 20° chord at its least
speed. The two speed denominators in the angular difference are replaced
by the endpoints that weaken the bound. The remaining expression is
concave in the common frequency correction, so its lower bound is the
smaller endpoint of the remaining correction interval. This certifies
the outcome over the full box and does not infer a material or mounting
parameter. The reported offsets are calculation inputs, not evidence
that the instruments had those errors.
