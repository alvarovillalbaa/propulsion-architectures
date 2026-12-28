# First-mode prediction at a held-out Hunter pitch

The [shared-pitch proof](../hunter-shared-pitch-v1.1/README.md)
bound the smallest extra allowance after seeing all the readings.
Hold out one complete pitch series at a time and use the same
shape constraints with measured frequencies from the two donor
angles. The speeds at which a prediction is requested are known
before scoring. The zero-speed ordinate is shared and free.

Each fold has an outer and inner training set. The outer set
uses the necessary frequency-window relaxations for independent
half-rpm speed allowances and the upper sine bounds. The inner
set uses printed speeds and the lower sine bounds. If the outer
fit fails the raw display allowance, record a training refusal.
A feasible inner fit gives an explicit donor-compatible shape.

To project a target ordinate, fix the extra donor allowance at
zero and translate the linear program around the feasible
training shape. Represent each signed displacement as a
difference of nonnegative variables. The largest displacement
in either direction gives one endpoint. The audit checks the
primal shape and a dual inequality in the original coordinates.
An overlap with the inner interval proves that one reading can
be matched at its printed speed. The corresponding curves may
vary between target readings.

After scoring those intervals, reveal the whole held-out series.
Test a single shape with the provably necessary all-reading
allowance assigned to the held pitch alone. The registered
speed placements are the original printed speeds and the
previous active-chord placements. A feasible solution under
these settings attains the inherited lower bound even with
the donor readings unexpanded. This diagnostic uses revealed
targets and is separate from the held-out prediction.
