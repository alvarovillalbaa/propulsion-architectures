# Relative scale required by Hunter's shared-pitch shape

Use the 14 measured first-mode frequencies in Hunter's Table 2, the
common additive offset box and the display allowances of the
[common-zero study](../hunter-common-zero-v1/README.md). If the speed and
frequency axes are multiplied by positive gains `g_s` and `g_f` after
the common additive corrections, then `γ=(g_s/g_f)²` multiplies all
speed-normalized bounds in the unscaled coordinates. Concavity and the
common stationary value are preserved.
[Hunter, Table 2](https://ntrs.nasa.gov/api/citations/19710003548/downloads/19710003548.pdf#page=62)

The active 20° chord still gives a necessary frequency correction
`t=N(b)/D(b)` from below for each common speed correction `b`.
The 0° and 40° angular comparison supplies a second necessary
condition `γ sin(40°) ≥ A`. At printed speeds it compares the 40°
reading at 2,530 rpm to an interpolated lower chord of the 0° shape.
With independent half-rpm allowances it compares the 0° reading
at 3,583 rpm to a left extrapolation of the two subsequent 40°
readings. Concavity bounds the latter extrapolation from above.
Raising the comparator speed, lowering the first extrapolation speed
and raising the second extrapolation speed weaken that bound. Both
frequency gaps grow with the common frequency correction.

Substitute the necessary frequency correction. The normalized angular
gap is then rational in the common speed correction. Use exact
Bernstein bounds on its derivative numerator to certify where it is
smallest across the complete speed correction box. Construct the
shared-pitch witness at that boundary, with the exact symbolic
40° cap `γ sin(40°)=A`. For feasibility, use stricter rational
bounds on the 20° and slope terms. If the witness passes every
reading, the minimum square gain ratio is `A/sin(40°)`.

The inferred scale ratio is conditional on the shape assumptions and
the declared observation boxes. Actual instrument scales and mount
behavior remain unmeasured.
