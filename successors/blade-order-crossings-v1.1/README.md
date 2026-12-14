# Refine the first-flap crossing intervals

The [first capture](../blade-order-crossings-v1/README.md) isolated six
candidate crossing intervals narrower than 0.74 rpm. Four retained
opposite signs without a uniqueness certificate. Register closer
outer secants at 1, 2 and 4 rpm, starting with the shortest offset, for
those four intervals. This refinement was chosen after examining the
1.0.0 slope bounds. The source corners and speed partition remain the
ones used in that capture.

Where uniqueness is certified, reduce the enclosing interval to
0.01 rpm using exact point signs. Try the midpoint first, then the
first and third quarter points if the midpoint is inconclusive. If all
three fail, retain the current enclosure. Use the same pointwise Ritz
and residual bound in the refinement and audit all decisive signs by
tip-oriented local integration.

Run `python3.12 -B run_refinement.py seal` from this directory, then
`capture --freeze-sha256 PIN` on the same script. Run `replay` or
`audit` with both `--freeze-sha256 PIN` and `--study-sha256 HASH`.
